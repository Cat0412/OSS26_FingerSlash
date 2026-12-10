# OSS26-FruitNinja_app
A webcam-controlled fruit slicing game using real-time hand tracking and Pygame.

## 설치

Python 3.10 이상이 필요합니다.

```powershell
git clone https://github.com/Cat0412/OSS26_FingerSlash.git
cd OSS26_FingerSlash
python -m venv .venv
.venv\Scripts\Activate.ps1        # macOS/Linux: source .venv/bin/activate
pip install -e ".[test]"
```

`.[test]`는 테스트용 pytest까지 설치합니다. 게임만 실행하려면 `pip install -e .`로 충분합니다.

## 실행

```powershell
python main.py
```

창을 닫으면 종료됩니다. 지금은 마우스 입력 기준으로 개발 중이며, 손 인식 라이브러리는 나중에 연결합니다.

마우스로 시작하거나 재시작하려면 `python main.py --input mouse`를 실행한 뒤 왼쪽 버튼을 누른 채 START 또는 RESTART 위에 1초 머무세요.

## 테스트

```powershell
pytest
```

화면 없이 실행하려면(CI와 같은 방식) SDL 더미 드라이버를 쓰고 프레임 수를 정합니다.

```powershell
$env:SDL_VIDEODRIVER = "dummy"
python main.py --max-frames 60
Remove-Item Env:SDL_VIDEODRIVER   # 해제하지 않으면 이 창에서 게임 창이 뜨지 않음(또는 새 창 열기)
```
## 팀 규칙(Team Rules)

팀의 협업 규칙은 team-rules.md를 참고하세요.
