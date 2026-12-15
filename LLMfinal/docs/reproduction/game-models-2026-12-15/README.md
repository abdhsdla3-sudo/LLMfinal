# 실제 Minecraft·4B·8B 실행 재현 결과

**2026-12-15, 제출 소스에서 실제 게임 실행·백엔드 연결·두 모델의 답변 표시를 확인했습니다.** [교수자용 재현 명령](../../REPRODUCE_FOR_GRADING.md)을 따라 같은 검사를 실행할 수 있습니다.

## 수행한 범위

1. 제출 소스를 별도 폴더에 복사하되 기존 `build/`, `.gradle/`, 게임 설정·월드를 가져오지 않았습니다.
2. 시스템의 JDK 21·Python 3.11·Ollama 0.40.22와 이미 설치된 모델, 전역 Gradle 의존성 캐시를 사용했습니다. 새 PC·새 운영체제 전체 설치 검사는 아닙니다.
3. 미세 조정 4B GGUF의 크기·SHA-256을 확인했습니다. 같은 GGUF를 **새 임시 Ollama 태그로 실제 등록**하는 검사도 수행하고 해당 임시 태그만 정리했습니다. [등록 결과](4b-registration-check.json)
4. 각 모델마다 실제 Minecraft 1.21.10 창과 임시 싱글플레이 월드를 실행했습니다. K 질문 창의 전송과 게임 명령을 자동 조작해 실제 게임 상태를 제출 백엔드로 보냈습니다.
5. `llmStatus=generated`, 비어 있지 않은 답변, 게임의 채팅·HUD 표시와 PNG 저장을 확인했습니다. 가짜 모델·HTTP 모의 서버·규칙 대체 답변으로 통과시키지 않았습니다.

## 결과

| 모델 | 광질 준비 질문 | 역방향 중계기·램프 질문 | 게임 검사 |
| --- | --- | --- | --- |
| MineAssist 미세 조정 4B Q4_K_M | generated / 약 0.950초 | generated / 약 1.700초 | 통과 |
| Qwen3 8B Q4_K_M | generated / 약 1.163초 | generated / 약 2.947초 | 통과 |

시간은 이 PC에서 모델을 먼저 로드한 뒤 질문 전송부터 게임 응답 수신까지 측정한 단일 사례입니다. 모델 다운로드·로딩·게임 시작 시간은 포함하지 않으며, 평균 성능·최소 사양·다른 PC의 응답 시간을 보장하는 수치가 아닙니다.

- 모델별 실행 결과: [4B](4b/result.json) · [8B](8b/result.json)
- 전체 결과: [summary.json](summary.json) — `allPassed: true`
- 게임이 기록한 답변: [4B](4b/submission-results.json) · [8B](8b/submission-results.json)
- 실제 백엔드 요청·응답: [4B](4b/requests) · [8B](8b/requests)
- 실행 로그: [4B Gradle](4b/gradle.log) · [8B Gradle](8b/gradle.log)
- 모델·버전 정보: [environment.json](environment.json), [실행 출처·소스 해시](provenance.json)

### 4B 실제 게임 화면

[K 질문 창](4b/submission-question-window.png)

![4B: 광질 준비 질문의 실제 답변](4b/submission-survival-answer.png)

![4B: 꺼진 램프와 역방향 중계기를 관측한 실제 답변](4b/submission-redstone-answer.png)

### 8B 실제 게임 화면

[K 질문 창](8b/submission-question-window.png)

![8B: 광질 준비 질문의 실제 답변](8b/submission-survival-answer.png)

![8B: 꺼진 램프와 역방향 중계기를 관측한 실제 답변](8b/submission-redstone-answer.png)

광질 사례의 체력 7/20·휴대품 안내와 회로의 부품 상태 요약은 코드가 관측해 붙인 부분입니다. 그 뒤의 설명은 실제 모델 결과입니다. 이 검사는 응답 전달 경로를 확인하며, 답변의 모든 내용을 사람 채점 정답으로 판정한 것은 아닙니다.

## 발견한 실행 조건

깊게 중첩한 새 작업 경로(프로젝트 절대 경로 65자)에서는 Minecraft 시작 중 Fabric/Mixin 타입 변환과 `FabricLoaderImpl` 클래스 로더 초기화 오류가 발생했습니다. 이 경우 두 모델 모두 게임 질문 단계에 도달하지 못했습니다. [실패 기록](long-path-failure)

이후 **같은 소스를 더 짧은 새 경로(39자)**에 두고 기존 프로젝트 빌드·게임 설정 없이 다시 실행하자 두 모델 모두 통과했습니다. 정확한 Fabric 내부 원인을 전부 분석한 것은 아니며, 교수자 절차에는 `C:\Projects\LLMfinal\LLMfinal`처럼 짧은 위치를 사용하도록 명시했습니다. 실패를 모델 답변 성공이나 정확도 결과에 포함하지 않았습니다.

## 해석의 한계

- 실제 게임은 Fabric Client GameTest가 만든 월드이며, 직접 수동 플레이의 모든 조작을 검사한 것은 아닙니다. 별도 수동 실행 명령도 제공합니다.
- GPU는 RTX 4070 SUPER 12GB입니다. GPU 없는 PC·다른 운영체제·개인 모드팩에서의 동작은 이번 검사 범위가 아닙니다.
- 실행 모델은 기존 4B GGUF와 8B입니다. QLoRA 재학습·양자화를 다시 수행하지 않았습니다.
- 총 두 질문을 모델별로 확인한 연결 검사입니다. 커뮤니티 61문항 정답률을 새로 측정한 결과가 아닙니다.
- 로그의 사용자·작업 폴더 경로만 자리표시자로 바꿨습니다. 게임 요청·응답 JSON과 PNG는 원본이며, [SHA-256 목록](SHA256SUMS.txt)으로 공개한 파일을 확인할 수 있습니다.
