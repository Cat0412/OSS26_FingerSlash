"""최고 점수의 안전 저장, 저장 위치, 예전 기록 이전을 검증한다."""

import json

import pytest

from finger_slash_game import high_score
from finger_slash_game.high_score import default_score_path, load_high_score, save_high_score


def test_interrupted_save_keeps_old_record(monkeypatch, tmp_path):
    """바꿔 넣기 직전에 실패해도 기존 기록이 남고 .tmp 파일이 남지 않는다."""
    path = tmp_path / "highscore.json"
    path.write_text('{"score": 5}', encoding="utf-8")

    def crash(*args):
        """저장 도중 꺼진 상황을 흉내 낸다."""
        raise OSError("crash")

    monkeypatch.setattr(high_score.os, "replace", crash)

    assert save_high_score(9, str(path)) is False
    assert load_high_score(str(path)) == 5
    assert [p.name for p in tmp_path.iterdir()] == ["highscore.json"]


def test_env_dir_is_used_and_created(data_dir):
    """환경 변수로 지정한 폴더를 쓰고, 없으면 만든다."""
    assert not data_dir.exists()
    assert default_score_path() == str(data_dir / "highscore.json")
    assert data_dir.is_dir()


@pytest.mark.parametrize(
    ("legacy", "new", "expected"),
    [
        ('{"score": 30, "date": "2026-01-01"}', None, 30),  # 예전 기록만 있음
        ('{"score": 30, "date": "2026-01-01"}', '{"score": 10}', 30),  # 예전 기록이 더 높음
        ('{"score": 30, "date": "2026-01-01"}', '{"score": 50}', 50),  # 새 기록이 더 높음
        ("{not json", None, 0),  # 깨진 예전 파일
        (None, None, 0),  # 파일 없음
    ],
)
def test_legacy_record_migration(monkeypatch, tmp_path, data_dir, legacy, new, expected):
    """실행 폴더의 예전 기록은 더 높을 때만 복사되고, 원래 파일은 바뀌지 않는다."""
    work = tmp_path / "work"
    work.mkdir()
    monkeypatch.chdir(work)
    if legacy is not None:
        (work / "highscore.json").write_text(legacy, encoding="utf-8")
    if new is not None:
        data_dir.mkdir()
        (data_dir / "highscore.json").write_text(new, encoding="utf-8")

    path = default_score_path()

    assert load_high_score(path) == expected
    if legacy is not None:
        assert (work / "highscore.json").read_text(encoding="utf-8") == legacy
    if expected == 30:
        assert json.loads((data_dir / "highscore.json").read_text(encoding="utf-8"))["date"] == "2026-01-01"
