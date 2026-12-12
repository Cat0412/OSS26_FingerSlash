"""최고 점수 파일이 실행 폴더가 아닌 사용자 데이터 폴더에 저장되는지 검증한다."""

import json
import os
import sys
from pathlib import Path

import pytest

from finger_slash_game import high_score
from finger_slash_game.game import run
from finger_slash_game.high_score import (
    APP_DIR_NAME, DATA_DIR_ENV, default_score_path, load_high_score, save_high_score, user_data_dir,
)


def test_env_override_is_used(isolated_data_dir):
    """환경 변수가 있으면 그 폴더를 그대로 쓴다."""
    assert user_data_dir() == isolated_data_dir


@pytest.mark.parametrize(
    ("platform", "env", "expected"),
    [
        ("win32", {"LOCALAPPDATA": "/w/local"}, Path("/w/local") / APP_DIR_NAME),
        ("linux", {"XDG_DATA_HOME": "/x/data"}, Path("/x/data") / APP_DIR_NAME),
        ("linux", {}, Path("/h") / ".local" / "share" / APP_DIR_NAME),
        ("darwin", {}, Path("/h") / "Library" / "Application Support" / APP_DIR_NAME),
    ],
)
def test_platform_default_dirs(monkeypatch, platform, env, expected):
    """운영체제마다 사용자별 데이터 폴더 아래 앱 폴더를 쓴다."""
    for name in (DATA_DIR_ENV, "LOCALAPPDATA", "APPDATA", "XDG_DATA_HOME"):
        monkeypatch.delenv(name, raising=False)
    for name, value in env.items():
        monkeypatch.setenv(name, value)
    monkeypatch.setattr(sys, "platform", platform)
    monkeypatch.setattr(Path, "home", staticmethod(lambda: Path("/h")))

    assert user_data_dir() == expected


def test_default_score_path_creates_private_folder(isolated_data_dir):
    """기본 경로를 구하면 폴더가 생기고, POSIX에서는 본인만 접근할 수 있다."""
    path = Path(default_score_path())

    assert path.parent == isolated_data_dir
    assert isolated_data_dir.is_dir()
    if os.name == "posix":
        assert isolated_data_dir.stat().st_mode & 0o077 == 0


def test_default_score_path_survives_mkdir_error(monkeypatch):
    """폴더를 만들 수 없어도 오류 없이 경로를 돌려준다."""
    def deny_mkdir(self, *args, **kwargs):
        """폴더 생성 권한 오류를 흉내 낸다."""
        raise PermissionError("mkdir denied")

    monkeypatch.setattr(Path, "mkdir", deny_mkdir)

    assert default_score_path().endswith("highscore.json")


def test_save_replaces_file_and_leaves_no_temp(tmp_path):
    """저장 후 임시 파일이 남지 않고 새 기록이 들어 있다."""
    path = tmp_path / "highscore.json"
    path.write_text('{"score": 5}', encoding="utf-8")

    assert save_high_score(9, str(path)) is True
    assert load_high_score(str(path)) == 9
    assert [p.name for p in tmp_path.iterdir()] == ["highscore.json"]


def test_failed_replace_keeps_old_record(monkeypatch, tmp_path):
    """바꿔치기에 실패하면 기존 기록을 유지하고 임시 파일을 지운다."""
    path = tmp_path / "highscore.json"
    path.write_text('{"score": 5}', encoding="utf-8")

    def deny_replace(*args):
        """파일 교체 오류를 흉내 낸다."""
        raise PermissionError("replace denied")

    monkeypatch.setattr(high_score.os, "replace", deny_replace)

    assert save_high_score(9, str(path)) is False
    assert json.loads(path.read_text(encoding="utf-8"))["score"] == 5
    assert [p.name for p in tmp_path.iterdir()] == ["highscore.json"]


def test_run_does_not_write_to_current_folder(monkeypatch, tmp_path, isolated_data_dir):
    """score_path 없이 실행해도 실행한 폴더에 파일을 만들지 않는다."""
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    work = tmp_path / "work"
    work.mkdir()
    monkeypatch.chdir(work)

    run(max_frames=2, fixed_dt=1 / 60)

    assert list(work.iterdir()) == []
    assert isolated_data_dir.is_dir()
