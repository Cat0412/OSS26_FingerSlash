"""모든 테스트에 공통으로 적용하는 설정."""

import pytest

from finger_slash_game.high_score import DATA_DIR_ENV


@pytest.fixture(autouse=True)
def isolated_data_dir(monkeypatch, tmp_path):
    """테스트가 실제 사용자 폴더에 최고 점수를 쓰지 않도록 저장 폴더를 임시 폴더로 바꾼다."""
    folder = tmp_path / "user-data"
    monkeypatch.setenv(DATA_DIR_ENV, str(folder))
    return folder
