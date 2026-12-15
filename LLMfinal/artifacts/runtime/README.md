# 2026-12-15 제출 소스로 빌드한 실행 파일

- [mineassist-0.28.3.jar](mineassist-0.28.3.jar): Fabric 1.21.10의 `mods` 폴더에 넣는 모드입니다.
- [mineassist-backend-0.19.2.zip](mineassist-backend-0.19.2.zip): 위 JAR와 같은 빌드의 Python 백엔드입니다. `mods` 폴더에 넣지 않습니다.

백엔드 테스트 365개와 Java 검사·빌드가 통과한 결과물입니다. 두 파일의 백엔드 manifest가 같고 내부 파일 해시도 일치함을 확인했습니다. [검증 결과·SHA-256](../../docs/reproduction/submission-verification-2026-12-15.json)

이 두 파일만으로 Minecraft·Fabric API·Python·Ollama·모델이 모두 준비되는 것은 아닙니다. 수동 설치는 [백엔드 묶음 안내](../../distribution/README.md)를 따릅니다. 처음 사용하는 분은 전용 Python·4B 모델을 포함한 [간편 설치 Release](https://github.com/abdhsdla3-sudo/MineAssist/releases/tag/v0.28.3-20261207)와 [설치 안내](../../GETTING_STARTED.md)를 사용하세요.
