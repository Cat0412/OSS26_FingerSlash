"""최고 점수를 사용자별 데이터 폴더의 JSON 파일에 보관한다."""

import json
import os
import sys
from datetime import date
from pathlib import Path

APP_DIR_NAME = "finger-slash-game"
SCORE_FILE_NAME = "highscore.json"
DATA_DIR_ENV = "FINGER_SLASH_DATA_DIR"  # 저장 폴더를 바꿀 때 쓰는 환경 변수


def user_data_dir() -> Path:
    """운영체제의 사용자별 앱 데이터 폴더를 돌려준다 (폴더는 만들지 않는다).

    실행한 폴더(레포 루트 등)에 파일이 생기지 않도록 사용자 폴더 아래에 둔다.
    FINGER_SLASH_DATA_DIR이 있으면 그 경로를 그대로 쓴다.

    Returns:
        Windows: %LOCALAPPDATA%\\finger-slash-game
        macOS: ~/Library/Application Support/finger-slash-game
        그 밖: $XDG_DATA_HOME/finger-slash-game (없으면 ~/.local/share/finger-slash-game)
    """
    override = os.environ.get(DATA_DIR_ENV)
    if override:
        return Path(override)
    if sys.platform == "win32":
        base = os.environ.get("LOCALAPPDATA") or os.environ.get("APPDATA")
        root = Path(base) if base else Path.home() / "AppData" / "Local"
    elif sys.platform == "darwin":
        root = Path.home() / "Library" / "Application Support"
    else:
        xdg = os.environ.get("XDG_DATA_HOME")
        root = Path(xdg) if xdg else Path.home() / ".local" / "share"
    return root / APP_DIR_NAME


def default_score_path() -> str:
    """사용자 데이터 폴더를 만들고 그 안의 최고 점수 파일 경로를 돌려준다.

    폴더는 본인만 접근하도록 0o700으로 만든다 (Windows에서는 권한 값이 무시된다).
    폴더를 만들 수 없어도 오류를 내지 않는다. 그때는 저장이 False로 끝나고 게임은 계속된다.
    """
    folder = user_data_dir()
    try:
        folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    except OSError:
        pass
    return str(folder / SCORE_FILE_NAME)


def load_high_score(path: str) -> int:
    """기존 기록을 읽고 파일이 없거나 읽을 수 없거나 형식이 잘못되면 0을 반환한다."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return 0
    score = data.get("score") if isinstance(data, dict) else None
    return score if type(score) is int and score >= 0 else 0


def save_high_score(score: int, path: str) -> bool:
    """기존 점수를 넘겼을 때 저장에 성공하면 True, 쓰기 오류가 나면 False를 반환한다.

    임시 파일에 먼저 쓰고 바꿔치기해서, 저장 도중 꺼져도 기존 기록이 깨지지 않는다.
    """
    if score <= load_high_score(path):
        return False
    record = {"score": score, "date": date.today().isoformat()}
    target = Path(path)
    temp = target.with_name(target.name + ".tmp")
    try:
        temp.write_text(json.dumps(record), encoding="utf-8")
        os.replace(temp, target)
    except OSError:
        try:
            temp.unlink(missing_ok=True)
        except OSError:
            pass
        return False
    return True
