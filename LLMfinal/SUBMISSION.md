# LLMfinal 제출 자료 안내

2026-12-15 보완. 프로젝트 이름은 MineAssist다. 제출 경로는 공개 과제 저장소 `abdhsdla3-sudo/LLMfinal`의 기본 브랜치에 있는 **`LLMfinal/` 폴더**다. 빌드와 학습 데이터 검사 명령은 해당 폴더 안에서 실행한다. 제출 링크는 https://github.com/abdhsdla3-sudo/LLMfinal/tree/main/LLMfinal 이다.

## 코드와 데이터 위치

| 위치 | 내용 |
| --- | --- |
| `fabric/src/` | Minecraft Java 모드와 Java 검사 코드 |
| `backend/` | Python Backend와 테스트 |
| `knowledge/`, `sources/` | RAG 지식·출처·평가 질문과 기준 자료 |
| `tools/finetuning/` | 데이터 검사·모델 다운로드·QLoRA 학습 코드 |
| `training/pilot-v1/` | 초기 8B 실험 데이터: 학습 96 / 검증 16 / 평가·예비 32 |
| `training/pick-v3/` | 4B 초기 pick 데이터: 학습 495 / 검증 45 |
| `training/pick-v4/` | 배포 4B pick 데이터: 학습 457 / 검증 43 |
| `docs/knowledge/evidence/qlora-pilot-2026-11-24/` | 초기 실험 설정·환경·학습 기록·원본 평가 답변 |
| `docs/report/` | 기존 최종 보고서 PDF·Word와 시연·발표 이미지 |
| `docs/presentation/4B-update/` | 4B 변경 사항 보완 발표 PDF 5장, 슬라이드 이미지·생성 배경·작성 코드 |
| `docs/presentation/original/` | 데스크탑에서 복원한 기존 13쪽 발표 PPTX |
| `docs/knowledge/evidence/model-size-2026-12-06/` | 기존 커뮤니티·모델 비교 원본 답변, AI 판정 CSV, 4B 학습 로그와 해시 목록 |
| `artifacts/pick-v4-adapter/` | 선택된 4B v4 LoRA 가중치와 이식 가능한 기반 모델 설정 |
| `artifacts/runtime/` | 12-15 제출 소스로 빌드한 모드 JAR와 같은 빌드의 백엔드 ZIP |
| `distribution/` | 설치·AI 설정 도우미 코드와 외부 자료 출처·권리 안내 |

[학습 데이터 안내](training/README.md) · [개발 환경·재현 명령](docs/DEVELOPMENT_ENVIRONMENT.md) · [설치 안내](GETTING_STARTED.md)

## 현재 확보한 것과 포함하지 않는 자료

- 초기 8B 실험의 고정 학습·평가 데이터와 원본 실험 기록은 포함되어 있다.
- 4B v3/v4의 고정 학습·검증 데이터, 평가 질문, 학습·평가 코드와 결과 요약 문서는 포함되어 있다.
- 최신 4B 비교의 원본 답변·판정 CSV와 학습 로그를 데스크탑에서 확보해 [원본 기록 폴더](docs/knowledge/evidence/model-size-2026-12-06/README.md)에 추가했다. 원래 `build/community-eval/`, `build/model-size/`의 파일을 바이트 그대로 보존했다. 새 추론 결과나 요약표로 재구성한 자료가 아니다.
- 선택된 4B v4 LoRA 어댑터도 [artifacts](artifacts/pick-v4-adapter/README.md)에 포함했다. 가중치는 원본과 같으며, 로컬 캐시 경로가 든 설정만 공식 모델 ID·고정 리비전으로 바꿨다. 전체 기반 모델·병합 가중치는 포함하지 않는다. 실행용 4B GGUF는 [기존 GitHub Release](https://github.com/abdhsdla3-sudo/MineAssist/releases/tag/v0.28.3-20261207)의 전체 분할 ZIP에 제공된다. 12-12 노트북 검증에서 분할 파일과 추출한 GGUF 해시를 확인했다.
- [기존 발표 PPTX 13쪽](docs/presentation/original/MineAssist-프로젝트발표본.pptx)을 데스크탑에서 추가했다. [4B 보완 발표 PDF](docs/presentation/4B-update/MineAssist-4B-보완발표.pdf)는 변경 내용을 설명하는 별도 5쪽이며 14~18쪽 번호를 사용한다. 기존 최종 보고서도 함께 포함했다.

원본 자동 평가 JSON은 각각 158개 사례이며, 채점 규칙이 있는 사례와 목표 해석을 고정해 비교하면 128개다. 기존 문서의 '74문항' 표기와 집계 분모 차이는 [집계 정정 설명](docs/knowledge/evidence/model-size-2026-12-06/README.md#집계-표기의-정정)에 구분했다. 커뮤니티 61개 판정 표는 원본 CSV와 일치한다.

## 검증 범위

### 2026-12-12 노트북에서 수행한 검증

원본 MineAssist 저장소의 기준 소스 커밋은 `35f34503bca39cf16973571d840a59c9ef163c72`이다. 제출본에는 이후 학습 재현 수정과 발표 보완 자료를 포함했다.

- Windows, Java 21 및 Python 3.11에서 `gradlew.bat check build --no-daemon --console=plain` 성공. 백엔드 테스트 365개와 Java·배포 JAR 검사 완료.
- 제출 폴더에서 `gradlew.bat -PclientGameTests -PofflineGameTests :fabric:runClientGameTest --no-daemon --console=plain` 성공. Minecraft 1.21.10 싱글플레이를 실행해 백엔드에 연결되지 않아도 플레이를 계속할 수 있는 경로를 확인했다.
- `pilot-v1`, `pick-v3`, `pick-v4`의 고정 해시·행 수·분리 검사를 통과했다.
- Ollama에 Release의 미세 조정 4B를 등록했다. 원본 4B와 미세 조정 4B 각각으로 `cave-lava` 시나리오의 실제 답변 생성을 확인했다. 자세한 결과는 [원본 4B](docs/reproduction/base-4b-smoke.json)와 [미세 조정 4B](docs/reproduction/tuned-4b-smoke.json)에 있다. 동일한 한 문항의 실행 검사 결과이며, Minecraft 클라이언트에서의 모델 연결은 이번 검사에 포함되지 않았다.
- QLoRA 재학습에는 CUDA와 BF16을 지원하는 GPU가 필요하다. 당시 노트북에는 해당 GPU가 없어 재학습·GGUF 재변환을 실행하지 못했다. 최신 61문항 성능 비교와 다른 PC의 최초 설치는 당시 실행 검증 범위에 포함되지 않았다.

### 2026-12-15 데스크탑에서 보완한 확인

- 원본 프로젝트의 추적 파일과 제출본을 비교해 빠진 소스·고정 데이터가 없음을 확인했다. 노트북에서 수정한 학습 재현 코드와 안내를 유지했다.
- 복원한 평가·학습 기록, 어댑터, 발표 PPTX 63개 파일의 SHA-256·크기를 [목록](docs/knowledge/evidence/model-size-2026-12-06/recovery-manifest.json)으로 기록했다.
- `python -X utf8 tools\verify_submission.py`로 해시와 기존 평가 집계를 다시 확인할 수 있다. GPU·Ollama·추가 라이브러리가 필요하지 않다. 학습 데이터는 기존 검사 도구로 별도 확인한다.
- 제출 폴더에서 `gradlew.bat check build --no-daemon --console=plain`이 통과했다. 백엔드 365개·Java·배포 JAR 검사와 빌드를 확인했고, [같은 빌드 실행 파일](artifacts/runtime/README.md)을 포함했다. [검증 결과](docs/reproduction/submission-verification-2026-12-15.json), [원본 집계 재검사 결과](docs/reproduction/recovered-artifacts-2026-12-15.json)를 보관한다.
- 위 원본 복원 단계는 기존 결과의 확보·재집계이며 새 추론 결과로 표시하지 않는다. 실제 게임·모델 답변 검증은 다음 추가 단계에서 별도로 수행했다.

### 2026-12-15 추가: 실제 게임·4B·8B 연결 재현

위 원본 복원 검사 후 실제 게임 실행 재현을 추가했다. [교수자용 준비·실행 절차](docs/REPRODUCE_FOR_GRADING.md)와 [모델별 실제 답변·게임 화면·원본 요청](docs/reproduction/game-models-2026-12-15/README.md)을 제공한다. K 질문 창 입력부터 실제 백엔드·선택 모델을 거쳐 게임의 채팅·HUD에 답변이 도착하는 경로를 검사한다.

기존 빌드·게임 설정이 없는 새 소스 폴더에서도 수행하되, Java·Python·Gradle 의존성 캐시·Ollama 및 설치 모델은 같은 데스크탑 환경을 사용한다. 새로운 PC 전체 설치, 61문항 정확도 재측정, QLoRA 재학습을 완료한 것으로 해석하지 않는다. 깊게 중첩된 경로에서 Fabric 초기화 오류가 발생해, 짧은 Windows 작업 경로를 재현 절차에 명시했다.

## 외부 자료와 기여 범위

Java 모드·Python Backend·검색 및 응답 검증·학습 및 평가 도구가 MineAssist 구현 범위다.
Minecraft, Fabric, Ollama, Qwen 등 기반 소프트웨어·모델과 위키·커뮤니티 질문의 출처는 프로젝트 자체 구현과 구분한다.
[배포 NOTICE](distribution/NOTICE.txt)와 각 데이터의 출처 기록을 참고한다.
