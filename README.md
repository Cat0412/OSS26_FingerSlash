# OSS26-FruitNinja_app

## 1. What it does

FingerSlash는 손끝으로 과일을 베는 것을 목표로 하는 Pygame 게임입니다.
현재 버전에서는 마우스 입력으로 시작 화면과 입력 표시를 확인할 수 있습니다.
웹캠 입력과 실제 과일 베기를 게임 화면에 연결하는 작업은 진행 중입니다.

## 2. Installation

Python 3.10~3.13 (3.14 이상은 Pygame 설치 파일이 아직 없음)이 필요합니다. [저장소](https://github.com/asimov-archive/OSS26-FruitNinja_app)에서
**Code → Download ZIP**으로 소스를 받아 압축을 풀고, `main.py`가 있는 폴더에서 아래 스크립트를 실행하세요.

| OS | 설치 | 실행 |
| --- | --- | --- |
| Windows | `install.bat` 더블클릭 | `play.bat` 더블클릭 |
| macOS/Linux | `sh install.sh` | `sh play.sh` |

설치 스크립트는 `.venv` 가상환경을 만들고 게임을 설치합니다. 다시 실행해도 됩니다.
테스트 도구까지 설치하려면 `install.bat dev` 또는 `sh install.sh dev`를 사용합니다.
버전을 고르려면 `set PYTHON=C:\경로\python.exe` 후 `install.bat`, 또는 `PYTHON=/경로/python3 sh install.sh`를 실행합니다.

스크립트 대신 직접 설치할 수도 있습니다.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[test]"
```

macOS/Linux에서는 `.\.venv\Scripts\python.exe` 대신 `.venv/bin/python`을 사용합니다.
게임만 실행할 경우에는 `-e .`로 설치할 수 있습니다.

## 3. Quick start

`play.bat`과 `play.sh`는 마우스 입력(`--input mouse`)을 켜고 게임을 시작합니다.
뒤에 붙인 옵션은 그대로 전달됩니다. 예: `sh play.sh --max-frames 60`

직접 실행할 때는 다음 명령을 사용합니다.

```powershell
.\.venv\Scripts\python.exe main.py --input mouse
```

`--input mouse` 없이 실행하면 웹캠이 연결되기 전까지 입력이 없어 START를 누를 수 없습니다.
왼쪽 버튼을 누른 채 START 위에 1초 동안 머무르면 시작 화면이 넘어갑니다.
RESTART가 표시될 때도 같은 방식으로 누릅니다. 창을 닫으면 종료됩니다.

- `--input mouse`: 마우스 입력을 켭니다.
- `--max-frames N`: N프레임 뒤 자동 종료합니다.
- `--help`: 실행 옵션을 표시합니다.

TODO: 웹캠 연결 후 손 인식 문제 해결 방법과 손을 빠르게 움직여 베는 조작법을 추가합니다.

## 4. Dependencies

| 패키지 | 최소 버전 | 용도 | 라이선스 |
| --- | --- | --- | --- |
| Pygame | 2.5 | 창, 그래픽, 마우스 입력 | LGPL 2.1 |
| NumPy | 1.24 | 좌표와 베기 판정 계산 | BSD 3-Clause |
| pytest | 8 | 선택 설치 `[test]` | MIT |

## 5. Tests

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

화면 없이 실행을 확인하려면 PowerShell에서 다음 명령을 사용합니다.

```powershell
$env:SDL_VIDEODRIVER = "dummy"
$env:SDL_AUDIODRIVER = "dummy"
.\.venv\Scripts\python.exe main.py --input mouse --max-frames 60
Remove-Item Env:SDL_VIDEODRIVER, Env:SDL_AUDIODRIVER
```

## 6. Documentation

- [팀 규칙](docs/team-rules.md)
- [게임 설치·실행 문서 작업](https://github.com/asimov-archive/OSS26-FruitNinja_app/issues/14)

## 7. Release

TODO: 이미지 처리 패키지의 TestPyPI 연동과 배포 확인 후 설치 옵션을 추가합니다.
실제 플레이 장면 GIF는 게임 화면 연동 후 추가합니다.

## 8. Team

| 이름 | GitHub |
| --- | --- |
| 양희 | asimov-hy |
| 김민찬 | QuivyGM |
| 하나근 | nageun-ha |
| 유재준 | yj2trigger |
| 이지민 | leejimin1016 |

AI를 사용한 변경은 PR에 도구, 사용 위치와 방식, 작성자가 직접 수정하거나 확인한 내용을 공개합니다.
자세한 협업 방식은 [팀 규칙](docs/team-rules.md)을 참고하세요.

## 9. License

[MIT License](LICENSE).
