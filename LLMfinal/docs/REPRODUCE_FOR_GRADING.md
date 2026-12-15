# 교수자용 실행 재현 안내

**목표:** 제출된 `LLMfinal/`의 Java 모드와 Python 백엔드로 Minecraft를 실행하고, 미세 조정 4B와 8B가 실제 질문에 답해 채팅·HUD에 표시되는지 확인합니다.

[2026-12-15 실제 게임 검증 결과·화면](reproduction/game-models-2026-12-15/README.md) · [개발 환경 전체](DEVELOPMENT_ENVIRONMENT.md)

## 1. 필요한 환경

- 검증한 플랫폼: Windows x64, Minecraft Java Edition 1.21.10.
- Java **JDK 21**, Python **3.11 이상**, Git, Ollama와 게임 창을 실행할 수 있는 그래픽 환경이 필요합니다.
- Windows의 Gradle 작업은 Python Launcher의 `py -3`를 사용하므로 Python 설치 시 Launcher도 함께 준비합니다. 아래에서 `python`과 `py -3`가 모두 Python 3.11 이상을 가리키는지 확인합니다.
- 최초 Gradle 실행에는 게임·Fabric 의존성 다운로드가 필요합니다. Ollama 모델도 별도 다운로드·등록해야 합니다.
- 이번 검증 PC는 RTX 4070 SUPER 12GB를 사용했습니다. 이 사양이 최소 사양이라는 뜻은 아닙니다. CPU·메모리가 다른 PC에서는 속도가 달라지고 모델 요청의 60초 제한에 걸릴 수 있습니다.
- QLoRA용 PyTorch·CUDA 학습 패키지는 **실행 재현에는 필요하지 않습니다.** 모델을 다시 학습할 때만 사용합니다.

## 2. 제출 코드 받기와 기본 검사

Windows 명령 프롬프트(CMD)에서 **`C:\Projects`처럼 짧은 경로**를 기준으로 실행합니다. 폴더가 없다면 먼저 만듭니다. ZIP으로 받았다면 같은 짧은 위치에 압축을 풀고 안쪽 `LLMfinal`로 이동합니다. 깊게 중첩된 Windows 경로에서는 이번 검사 중 Fabric 클래스 로더 초기화 오류가 발생했으므로 이 경로 조건도 재현 절차에 포함합니다.

```bat
if not exist C:\Projects mkdir C:\Projects
cd /d C:\Projects
git clone https://github.com/abdhsdla3-sudo/LLMfinal.git
cd /d LLMfinal\LLMfinal
java -version
python --version
py -3 --version
gradlew.bat check build --no-daemon --console=plain
python -X utf8 tools\verify_submission.py
```

이후 모든 명령의 기준 폴더는 **저장소 루트가 아닌 실제 프로젝트 `LLMfinal/`**입니다. `python` 명령이 없다면 Python 설치 후 새 CMD를 열거나, 같은 Python 3.11 이상을 가리키는 `py -3`로 바꿉니다. 위 소프트웨어 검사가 통과해도 모델 연결·실제 답변 성공까지 확인한 것은 아닙니다.

## 3. Ollama와 모델 준비

[공식 Ollama](https://ollama.com/download/windows)를 설치·실행하고 새 CMD를 엽니다. 8B는 다음 명령으로 준비합니다.

```bat
ollama --version
ollama pull qwen3:8b-q4_K_M
ollama list
```

**미세 조정 4B는 공개 Ollama 라이브러리의 기본 4B와 다릅니다.** `ollama pull mineassist-...`로 받을 수 없습니다. 다음 Release에서 전체 묶음을 받아 GGUF를 확보합니다.

[고정 배포 Release: v0.28.3-20261207](https://github.com/abdhsdla3-sudo/MineAssist/releases/tag/v0.28.3-20261207)

1. `.zip.001`, `.zip.002`, `Join-MineAssist.cmd`를 같은 폴더에 받습니다.
2. CMD 파일을 더블클릭해 ZIP을 합친 뒤 모두 압축 해제합니다. 개발 코드 재현에는 설치 EXE를 실행할 필요가 없습니다.
3. `AI 모델/MineAssist-Qwen3-4B-pick-v4-Q4_K_M.gguf`를 찾습니다. 크기는 2,497,278,912바이트이며 SHA-256은 `distribution/ai-setup.json`에 고정돼 있습니다.

아래에서 `C:\Downloads\MineAssist-0.28.3-공유용`은 실제 압축을 푼 위치로 바꿉니다. 재현 도구는 GGUF 크기·해시를 검사하고, 4B가 없으면 제출된 Modelfile로 `ollama create`를 실행합니다. 기존 모델이 있으면 덮어쓰지 않습니다. 8B는 위 명령으로 미리 받아야 합니다.

## 4. 두 모델로 실제 게임 검증

Ollama를 실행해 둔 상태에서 다음 명령을 실행합니다.

```bat
python -X utf8 tools\reproduce_models.py --model-file "C:\Downloads\MineAssist-0.28.3-공유용\AI 모델\MineAssist-Qwen3-4B-pick-v4-Q4_K_M.gguf" --output build\professor-run-1
```

두 모델이 이미 등록돼 있다면 GGUF 지정 없이 실행할 수 있습니다.

```bat
python -X utf8 tools\reproduce_models.py --models 4b 8b --output build\professor-run-2
```

이 도구는 **실제 Minecraft 창과 임시 싱글플레이 월드**를 모델별로 한 번씩 실행합니다. 실행 중 게임 창을 닫거나 조작하지 말고 종료될 때까지 기다립니다.

- K 질문 창을 열어 “나 지금 광질 가도 돼?”를 입력하고 전송합니다.
- 신호가 있는 가루·역방향 중계기·꺼진 램프를 배치하고 “이 램프가 왜 안 켜져?”를 실제 명령 경로로 질문합니다.
- 제출 백엔드의 선택 모델명을 확인하고, 게임에 도착한 응답이 `llmStatus=generated`이며 비어 있지 않은지 검사합니다. 규칙 대체 답변만 나오면 실패입니다.
- 질문 창과 두 답변의 화면, 백엔드 요청·응답 JSONL, 모델 정보, 게임 결과 JSON과 실행 로그를 저장합니다.

**성공 기준:** 종료 코드 0, 터미널의 `[4b] PASS`·`[8b] PASS`, 출력 폴더 `summary.json`의 `allPassed: true`입니다. 각 모델의 `result.json`, `submission-results.json`, PNG 3장과 `requests/`를 확인할 수 있습니다.

출력 폴더는 덮어쓰지 않습니다. 다시 실행할 때는 `build\professor-run-3`처럼 새 이름을 사용합니다. 이 검사는 전용 포트 18765와 임시 월드를 사용하고, 기존 `.minecraft`·런처 프로필·개인 월드·기존 백엔드를 변경하지 않습니다. 검증 전부터 로드돼 있지 않던 테스트 모델은 종료 시 메모리에서 내리도록 요청합니다.

## 5. 직접 플레이하며 확인하려면

위 자동 검증과 별개로 아래처럼 수동 실행할 수 있습니다. 첫 번째 CMD에서 모델을 선택하고 백엔드를 실행합니다.

```bat
set "MINEASSIST_LLM_MODEL=mineassist-qwen3-4b:pick-v4-q4_K_M"
start-ai-backend.cmd
```

두 번째 CMD에서 같은 프로젝트 폴더로 이동해 개발 클라이언트를 실행합니다.

```bat
gradlew.bat :fabric:runClient --no-daemon --console=plain
```

싱글플레이 월드에 들어가 `/ai status`로 선택 모델을 확인한 뒤 K로 질문합니다. 8B는 첫 번째 CMD의 백엔드를 Ctrl+C로 종료하고 `MINEASSIST_LLM_MODEL=qwen3:8b-q4_K_M`으로 바꿔 다시 실행합니다. 같은 포트에 두 백엔드를 동시에 켜지 않습니다. 자동 검증 도구의 포트 18765와 이 수동 실행의 기본 포트 8765는 별개입니다.

## 6. 실패 시 확인할 곳

| 증상 | 확인 |
| --- | --- |
| Ollama 연결 실패·모델 없음 | Ollama 앱 실행과 `ollama list`, 4B GGUF의 크기·해시·등록 여부 확인 |
| Java·Gradle 시작 실패 | JDK 21, `JAVA_HOME`, 첫 의존성 다운로드가 가능한 네트워크 확인 |
| 그래픽 초기화 실패 | 게임 창을 실행할 수 있는 그래픽 드라이버·데스크탑 세션 필요. 그래픽 없는 서버 검증은 이 절차의 대상이 아님 |
| Fabric 클래스 로더 초기화·Mixin 타입 변환 오류 | `C:\Projects\LLMfinal\LLMfinal`처럼 짧은 경로에서 새로 내려받아 재시도. 아래 원본 검증 기록에 경로별 결과를 구분함 |
| `generated`가 아니거나 시간 초과 | 모델 메모리·GPU 여유 확인. 해당 모델의 `backend.log`, `gradle.log`, `result.json` 확인 |
| 출력 폴더가 이미 있음 | 기존 결과를 보존하고 새 `--output` 이름 사용 |
| 포트 18765 사용 중 | 다른 프로그램을 강제 종료하지 말고 `--port 18766`처럼 빈 포트 지정 |

이번 기록은 실제 게임과 모델의 **연결·답변 표시 재현**입니다. 모든 질문의 정확도, 61문항 성능의 재측정, 4B 재학습·양자화 재현, 다른 PC의 최초 설치 전체를 완료했다는 뜻은 아닙니다.
