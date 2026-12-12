"""최고 점수 파일 접근이 거부될 때 읽기 기본값과 저장 결과를 검증한다."""

from pathlib import Path

from finger_slash_game import high_score
from finger_slash_game.high_score import load_high_score, save_high_score


def test_load_high_score_returns_zero_on_permission_error(monkeypatch, tmp_path):
    """파일 읽기가 거부되면 최고 점수를 0으로 반환한다."""
    path = tmp_path / "highscore.json"

    def deny_read(self, *args, **kwargs):
        """파일을 읽으려 할 때 Windows 파일 접근 오류를 흉내 낸다."""
        raise PermissionError("read denied")

    monkeypatch.setattr(Path, "read_text", deny_read)

    assert load_high_score(str(path)) == 0


def test_save_high_score_preserves_record_on_permission_error(monkeypatch, tmp_path):
    """새 최고 점수의 쓰기가 거부되면 기존 기록을 유지한다."""
    path = tmp_path / "highscore.json"
    existing = '{"score": 10}'
    path.write_text(existing, encoding="utf-8")

    def deny_write(*args, **kwargs):
        """기존 파일을 갱신하려 할 때 쓰기 권한 오류를 흉내 낸다."""
        raise PermissionError("write denied")

    monkeypatch.setattr(high_score.tempfile, "mkstemp", deny_write)

    assert save_high_score(20, str(path)) is False
    assert path.read_text(encoding="utf-8") == existing


def test_save_high_score_with_missing_parent(tmp_path):
    """상위 폴더가 없으면 저장 실패를 반환한다."""
    path = tmp_path / "missing" / "highscore.json"

    assert save_high_score(20, str(path)) is False
    assert not path.exists()


def test_high_score_path_is_directory(tmp_path):
    """폴더를 점수 파일로 넘겨도 기본값과 저장 실패를 반환한다."""
    assert load_high_score(str(tmp_path)) == 0
    assert save_high_score(20, str(tmp_path)) is False
    assert tmp_path.is_dir()
