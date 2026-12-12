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
    """사용자별 앱 데이터 폴더 경로를 돌려준다(폴더는 만들지 않는다).

    Returns:
        FINGER_SLASH_DATA_DIR이 있으면 그 경로. 없으면 Windows는 %LOCALAPPDATA%,
        macOS는 ~/Library/Application Support, 그 밖은 $XDG_DATA_HOME
        (없으면 ~/.local/share) 아래의 finger-slash-game 폴더.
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
    """데이터 폴더를 만들고, 예전 기록을 옮긴 뒤 최고 점수 파일 경로를 돌려준다.

    폴더는 본인만 접근하도록 0o700으로 만든다(Windows에서는 무시된다).
    예전 버전이 실행 폴더에 남긴 highscore.json이 새 기록보다 높으면 새 파일로 복사한다.
    예전 파일은 지우거나 고치지 않고, 깨졌거나 읽을 수 없으면 무시한다.

    Returns:
        <데이터 폴더>/highscore.json 경로 문자열. 폴더를 만들 수 없어도 오류를 내지 않는다
        (그때는 저장만 False로 끝나고 게임은 계속된다).
    """
    folder = user_data_dir()
    path = folder / SCORE_FILE_NAME
    try:
        folder.mkdir(mode=0o700, parents=True, exist_ok=True)
        legacy = Path(SCORE_FILE_NAME)  # 예전 위치: 게임을 실행한 폴더
        if load_high_score(str(legacy)) > load_high_score(str(path)):
            _write_atomic(path, legacy.read_text(encoding="utf-8"))
    except OSError:
        pass
    return str(path)


def load_high_score(path: str) -> int:
    """기존 기록을 읽고 파일이 없거나 읽을 수 없거나 형식이 잘못되면 0을 반환한다."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return 0
    score = data.get("score") if isinstance(data, dict) else None
    return score if type(score) is int and score >= 0 else 0


def _write_atomic(path: Path, text: str) -> bool:
    """같은 폴더의 .tmp 파일에 쓴 뒤 os.replace로 바꿔 넣는다.

    도중에 실패하거나 꺼져도 기존 파일은 그대로 남는다. 실패하면 .tmp를 지우고 False를 반환한다.
    """
    temp = path.with_name(path.name + ".tmp")
    try:
        temp.write_text(text, encoding="utf-8")
        os.replace(temp, path)
    except OSError:
        try:
            temp.unlink(missing_ok=True)
        except OSError:
            pass
        return False
    return True


def save_high_score(score: int, path: str) -> bool:
    """기존 점수를 넘겼을 때 저장에 성공하면 True, 쓰기 오류가 나면 False를 반환한다.

    임시 파일에 먼저 쓰고 바꿔 넣으므로 저장 도중 꺼져도 기존 기록이 깨지지 않는다.
    """
    if score <= load_high_score(path):
        return False
    record = {"score": score, "date": date.today().isoformat()}
    return _write_atomic(Path(path), json.dumps(record))
