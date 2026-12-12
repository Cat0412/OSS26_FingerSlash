"""최고 점수를 사용자별 데이터 폴더의 JSON 파일에 보관한다."""

import json
import os
import sys
import tempfile
import time
from contextlib import contextmanager
from datetime import date
from pathlib import Path

APP_DIR_NAME = "finger-slash-game"
SCORE_FILE_NAME = "highscore.json"
DATA_DIR_ENV = "FINGER_SLASH_DATA_DIR"  # 저장 폴더를 바꿀 때 쓰는 환경 변수
LOCK_TIMEOUT = 2.0  # 잠금을 기다리는 최대 시간(초)
LOCK_RETRY = 0.02  # 잠금을 다시 시도하는 간격(초)
LOCK_STALE = 10.0  # 이보다 오래된 잠금 파일은 꺼진 게임이 남긴 것으로 보고 지운다(초)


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
    비교와 복사는 save_high_score와 같은 잠금 안에서 하므로, 다른 창이 그사이 더 높은
    점수를 저장했으면 복사하지 않는다. 예전 파일은 지우거나 고치지 않고, 깨졌거나 읽을 수
    없으면 무시한다.

    Returns:
        <데이터 폴더>/highscore.json 경로 문자열. 폴더를 만들 수 없어도 오류를 내지 않는다
        (그때는 저장만 False로 끝나고 게임은 계속된다).
    """
    folder = user_data_dir()
    path = folder / SCORE_FILE_NAME
    try:
        folder.mkdir(mode=0o700, parents=True, exist_ok=True)
        legacy = Path(SCORE_FILE_NAME)  # 예전 위치: 게임을 실행한 폴더
        legacy_score = load_high_score(str(legacy))
        if legacy_score > load_high_score(str(path)):
            _write_if_higher(path, legacy_score, legacy.read_text(encoding="utf-8"))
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


@contextmanager
def _score_lock(path: Path):
    """<점수 파일>.lock을 만들어 다른 게임 창과 읽기·비교·쓰기가 겹치지 않게 한다.

    잠금 파일은 os.open(O_CREAT | O_EXCL)로 만들고, 이미 있으면 LOCK_RETRY마다 다시
    시도한다. LOCK_STALE보다 오래된 잠금 파일은 꺼진 게임이 남긴 것으로 보고 지운다.
    블록이 끝나면 예외가 나도 잠금 파일을 지운다.

    Raises:
        TimeoutError: LOCK_TIMEOUT 안에 잠금을 얻지 못했을 때 (OSError의 하위 클래스).
        OSError: 잠금 파일을 만들 수 없을 때 (폴더 없음, 권한 없음 등).
    """
    lock = path.with_name(path.name + ".lock")
    deadline = time.monotonic() + LOCK_TIMEOUT
    while True:
        try:
            os.close(os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
            break
        except FileExistsError:
            try:
                if time.time() - lock.stat().st_mtime > LOCK_STALE:
                    lock.unlink()
                    continue
            except OSError:
                pass  # 그사이 잠금이 풀렸거나 지울 수 없다: 기다렸다가 다시 시도
            if time.monotonic() >= deadline:
                raise TimeoutError(f"{lock} is held by another game") from None
            time.sleep(LOCK_RETRY)
    try:
        yield
    finally:
        try:
            lock.unlink()
        except OSError:
            pass


def _write_atomic(path: Path, text: str) -> None:
    """저장마다 새로 만든 임시 파일에 쓰고 flush한 뒤 os.replace로 바꿔 넣는다.

    임시 파일 이름은 highscore.json.<임의 문자>.tmp라서 두 창이 같은 임시 파일을 쓰지 않는다.
    도중에 실패해도 기존 파일은 그대로 남고, 이번에 만든 임시 파일만 지운다.

    Raises:
        OSError: 임시 파일을 만들거나 쓰거나 바꿔 넣지 못했을 때.
    """
    fd, temp = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            file.write(text)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temp, path)
    except BaseException:
        try:
            os.unlink(temp)
        except OSError:
            pass
        raise


def _write_if_higher(path: Path, score: int, text: str) -> bool:
    """잠금 안에서 기록을 다시 읽고, score가 더 높을 때만 text를 저장한다.

    Returns:
        저장했으면 True. 기록이 같거나 높거나, 잠금을 못 얻었거나, 쓰기 오류가 나면 False.
        예외는 내지 않는다.
    """
    try:
        with _score_lock(path):
            if score <= load_high_score(str(path)):
                return False
            _write_atomic(path, text)
    except OSError:
        return False
    return True


def save_high_score(score: int, path: str) -> bool:
    """기존 점수를 넘겼을 때 저장에 성공하면 True, 쓰기 오류가 나면 False를 반환한다.

    잠금 안에서 기록을 다시 읽어 비교하므로 두 게임 창이 동시에 저장해도 높은 점수가 남는다.
    고유한 임시 파일에 먼저 쓰고 바꿔 넣으므로 저장 도중 꺼져도 기존 기록이 깨지지 않는다.
    잠금을 LOCK_TIMEOUT 안에 얻지 못하면 False를 반환하고 게임은 계속된다.
    """
    record = {"score": score, "date": date.today().isoformat()}
    return _write_if_higher(Path(path), score, json.dumps(record))
