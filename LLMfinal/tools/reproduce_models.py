"""Launch actual Minecraft client tests against submitted Backend and installed 4B/8B models.

Uses Python stdlib only. Does not install models, touch launcher profiles, or use personal worlds.
Run from LLMfinal: python -X utf8 tools/reproduce_models.py
"""
from __future__ import annotations

import argparse
import datetime
import importlib.util
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import time
from urllib.request import ProxyHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]
MODELS = {"4b": "mineassist-qwen3-4b:pick-v4-q4_K_M", "8b": "qwen3:8b-q4_K_M"}
OPENER = build_opener(ProxyHandler({}))


def request(url: str, data=None, timeout=10):
    raw = None if data is None else json.dumps(data).encode("utf-8")
    with OPENER.open(Request(url, raw, {"Content-Type": "application/json"}), timeout=timeout) as response:
        return json.load(response)


def save(path: Path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def run_one(label: str, output: Path, port: int, ollama: str, initially_loaded: set[str]):
    model = MODELS[label]
    out = output / label
    out.mkdir()
    report = {"model": model, "startedAt": datetime.datetime.now().astimezone().isoformat(), "passed": False}
    backend = None
    try:
        # Empty prompt loads the selected installed model; it is not a test answer.
        print(f"[{label}] Loading installed model {model}", flush=True)
        request(ollama + "/api/generate", {"model": model, "prompt": "", "stream": False,
                                           "keep_alive": "10m", "options": {"num_ctx": 8192}}, 180)
        save(out / "ollama-loaded.json", request(ollama + "/api/ps"))
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", port))  # Fail if occupied; never reuse or kill another Backend.
        env = os.environ.copy()
        env.update(MINEASSIST_LLM_PROVIDER="ollama", MINEASSIST_LLM_MODEL=model,
                   MINEASSIST_LLM_URL=ollama, MINEASSIST_LLM_TIMEOUT="60",
                   MINEASSIST_EMBEDDING_MODEL="", MINEASSIST_ANSWER_FORMAT="pick",
                   MINEASSIST_PLAY_LOG_DIR=str(out / "requests"))
        flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
        with (out / "backend.log").open("w", encoding="utf-8") as log:
            backend = subprocess.Popen([sys.executable, "-X", "utf8", "-m", "mineassist_backend", "--port", str(port)],
                                       cwd=ROOT / "backend", env=env, stdout=log, stderr=subprocess.STDOUT, creationflags=flags)
            health = None
            for _ in range(30):
                if backend.poll() is not None:
                    raise RuntimeError("Submitted Backend exited; inspect backend.log")
                try:
                    health = request(f"http://127.0.0.1:{port}/health", timeout=3)
                    break
                except OSError:
                    time.sleep(0.5)
            if not health or health.get("llm", {}).get("model") != model:
                raise RuntimeError("Selected-model Backend health check failed")
            save(out / "backend-health.json", health)
            print(f"[{label}] Starting actual Minecraft 1.21.10 test world", flush=True)
            args = ["-PclientGameTests", "-PsubmissionModelGameTests", f"-PsubmissionModel={model}",
                    f"-PsubmissionBackendPort={port}", ":fabric:runClientGameTest", "--no-daemon", "--console=plain"]
            command = ["cmd.exe", "/d", "/c", "gradlew.bat", *args] if os.name == "nt" else ["./gradlew", *args]
            report["command"] = ["gradlew.bat" if os.name == "nt" else "./gradlew", *args]
            with (out / "gradle.log").open("w", encoding="utf-8") as gradle_log:
                completed = subprocess.run(command, cwd=ROOT, env=env, stdout=gradle_log,
                                           stderr=subprocess.STDOUT, timeout=900, creationflags=flags)
            report["gradleExitCode"] = completed.returncode
            run = ROOT / "fabric/build/run/clientGameTest"
            result = run / "submission-results.json"
            if result.is_file():
                report["game"] = json.loads(result.read_text(encoding="utf-8"))
                shutil.copy2(result, out / result.name)
            screenshots = []
            for image in (run / "screenshots").glob("*submission-*.png"):
                name = image.name[image.name.index("submission-"):]
                target = out / name
                shutil.copy2(image, target)
                screenshots.append(name)
            report["screenshots"] = sorted(set(screenshots))
            cases = report.get("game", {}).get("cases", [])
            report["passed"] = (completed.returncode == 0 and len(cases) == 2
                                and all(row["llmStatus"] == "generated" and row["answer"].strip() for row in cases)
                                and len(report["screenshots"]) >= 3)
            if not report["passed"]:
                report["error"] = "Game/actual-generation/evidence checks failed; inspect gradle.log and cases"
    except Exception as failure:
        report["error"] = f"{type(failure).__name__}: {failure}"
    finally:
        if backend is not None and backend.poll() is None:
            backend.terminate()
            backend.wait(timeout=15)
        if model not in initially_loaded:
            try:
                request(ollama + "/api/generate", {"model": model, "keep_alive": 0}, 20)
            except OSError:
                pass
        report["finishedAt"] = datetime.datetime.now().astimezone().isoformat()
        save(out / "result.json", report)
        print(f"[{label}] {'PASS' if report['passed'] else 'FAIL'}: {report.get('error', 'actual answers and screenshots captured')}", flush=True)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--models", nargs="+", choices=MODELS, default=["4b", "8b"])
    parser.add_argument("--output", type=Path, default=ROOT / "build/reproduction-models")
    parser.add_argument("--port", type=int, default=18765)
    parser.add_argument("--model-file", type=Path, help="Optional released 4B GGUF; verify its hash and register if missing")
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535 or len(set(args.models)) != len(args.models):
        parser.error("Use a valid free port and distinct models")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)  # Never overwrite a previous run.
    ollama = "http://127.0.0.1:11434"
    version = request(ollama + "/api/version")
    installed = request(ollama + "/api/tags")
    available = {item["name"] for item in installed["models"]}
    if args.model_file:
        if "4b" not in args.models:
            parser.error("--model-file is only used with 4b")
        spec = importlib.util.spec_from_file_location("submission_ai_setup", ROOT / "distribution/ai-setup.py")
        setup = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(setup)
        settings = json.loads((ROOT / "distribution/ai-setup.json").read_text(encoding="utf-8"))
        gguf = setup.find_tuned_model(settings, ROOT, args.model_file.resolve())
        save(output / "4b-gguf-verified.json", settings["tunedModel"])
        if MODELS["4b"] not in available:
            executable = shutil.which("ollama") or str(Path(os.environ.get("LOCALAPPDATA", "")) / "Programs/Ollama/ollama.exe")
            setup.create_tuned_model(Path(executable), settings, gguf, {**os.environ, "OLLAMA_HOST": "127.0.0.1:11434"})
            installed = request(ollama + "/api/tags")
            available = {item["name"] for item in installed["models"]}
    missing = [MODELS[label] for label in args.models if MODELS[label] not in available]
    if missing:
        raise SystemExit("Install the selected models first; no automatic downloads: " + ", ".join(missing))
    initial = request(ollama + "/api/ps")
    save(output / "environment.json", {"python": sys.version.split()[0], "ollama": version,
         "models": [m for m in installed["models"] if m["name"] in {MODELS[label] for label in args.models}],
         "initialLoadedModels": initial})
    reports = [run_one(label, output, args.port, ollama, {m["name"] for m in initial["models"]}) for label in args.models]
    summary = {"allPassed": all(r["passed"] for r in reports), "runs": reports,
               "scope": "Actual Minecraft and model integration, not a model-training or accuracy reproduction"}
    save(output / "summary.json", summary)
    return 0 if summary["allPassed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
