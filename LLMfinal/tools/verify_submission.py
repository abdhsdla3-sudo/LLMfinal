"""Verify recovered submission artifacts and recount saved evaluations, without model calls."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "docs/knowledge/evidence/model-size-2026-12-06"


def verify() -> dict:
    manifest = json.loads((EVIDENCE / "recovery-manifest.json").read_text(encoding="utf-8"))
    for name, entry in manifest["files"].items():
        path = (ROOT / name).resolve()
        if not path.is_relative_to(ROOT) or not path.is_file():
            raise ValueError(f"Missing or invalid recovered file: {name}")
        with path.open("rb") as handle:
            digest = hashlib.file_digest(handle, "sha256").hexdigest()
        if digest != entry["sha256"] or path.stat().st_size != entry["bytes"]:
            raise ValueError(f"Recovered file differs from manifest: {name}")

    community = {}
    for name in ("8b", "4b-norule", "ft4b", "ft4bv4", "Q3_K_M"):
        path = EVIDENCE / "community-eval" / f"community-heldout-2026-12-06-{name}-판정.csv"
        with path.open(encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.DictReader(handle))
        if len(rows) != 61 or len({row["id"] for row in rows}) != 61:
            raise ValueError(f"Unexpected question count or repeated IDs: {path.name}")
        community[name] = dict(Counter(row["답변 평가"] for row in rows))

    # Fix the compared set before grading: outcome-dependent exclusion changes denominators.
    import score_live_answers as scorer
    regression = {}
    for path in sorted((EVIDENCE / "model-size").glob("live-*.json")):
        rows = json.loads(path.read_text(encoding="utf-8"))["results"]
        selected = [row for row in rows if row["case"] in scorer.RUBRIC or row["area"] == "목표 해석"]
        if len(rows) != 158 or len(selected) != 128:
            raise ValueError(f"Unexpected fixed evaluation set: {path.name}")
        regression[path.name] = {"recordedCases": len(rows), "fixedScoredCases": len(selected),
                                 "excludedWithoutRubric": len(rows) - len(selected),
                                 "grades": dict(Counter(scorer.grade(row)[0] for row in selected))}

    return {"recoveredFilesVerified": len(manifest["files"]), "communityAIGrades": community,
            "regressionRecount": regression, "modelInferencePerformed": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", type=Path, help="Optionally save the verification result")
    args = parser.parse_args()
    result = verify()
    text = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(text, encoding="utf-8")
    print(text)
