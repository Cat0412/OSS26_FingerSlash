"""최고 점수를 앱의 JSON 파일에 보관한다."""

import json
from datetime import date
from pathlib import Path


def load_high_score(path: str) -> int:
    """기존 기록을 읽고 파일이 없거나 읽을 수 없거나 형식이 잘못되면 0을 반환한다."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (FileNotFoundError, PermissionError, ValueError):
        return 0
    score = data.get("score") if isinstance(data, dict) else None
    return score if type(score) is int and score >= 0 else 0


def save_high_score(score: int, path: str) -> bool:
    """기존 점수를 넘겼을 때 저장에 성공하면 True, 쓰기 권한 오류가 나면 False를 반환한다."""
    if score <= load_high_score(path):
        return False
    record = {"score": score, "date": date.today().isoformat()}
    try:
        Path(path).write_text(json.dumps(record), encoding="utf-8")
    except PermissionError:
        return False
    return True
