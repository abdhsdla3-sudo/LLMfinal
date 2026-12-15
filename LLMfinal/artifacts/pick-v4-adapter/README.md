# 배포 4B v4의 학습된 LoRA 어댑터

2026-12-06 학습에서 선택한 **1에폭 체크포인트**입니다. 2026-12-15 데스크탑의 학습 작업 공간에서 복원했습니다. 학습 가중치 파일은 원본과 같은 SHA-256을 유지합니다.

- 기반 모델: `Qwen/Qwen3-4B-Instruct-2507`
- 기반 리비전: `cdbee75f17c01a7cc42f958dc650907174af0554`
- 가중치: `adapter_model.safetensors` (66,126,768바이트)
- 설정: `adapter_config.json`. 원본의 로컬 모델 캐시 경로를 공식 모델 ID와 고정 리비전으로 변경했습니다. 가중치는 변경하지 않았습니다.
- 학습 자료: [training/pick-v4](../../training/pick-v4)
- 원본 설정·학습 이력: [학습 기록](../../docs/knowledge/evidence/model-size-2026-12-06/training/pick-v4-4b)
- 출처·권리 안내: [LICENSE.txt](LICENSE.txt), [배포 NOTICE](../../distribution/NOTICE.txt)

이 파일은 독립 실행 가능한 전체 모델이나 Ollama용 GGUF가 아닙니다. PEFT 환경에서 위 기반 모델을 준비한 뒤 어댑터를 로드해야 합니다. 재학습 없이 원래 학습된 어댑터를 확보할 수 있도록 포함했습니다.

병합·양자화된 실행 모델은 [기존 배포 Release](https://github.com/abdhsdla3-sudo/MineAssist/releases/tag/v0.28.3-20261207)에 있으며, 변환 절차는 [개발 환경 문서](../../docs/DEVELOPMENT_ENVIRONMENT.md#7-4b-미세-조정-모델-다시-만들기)에 있습니다. 기반 모델 전체·병합된 전체 가중치·개인 월드는 이 제출 폴더에 포함하지 않습니다.
