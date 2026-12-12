"""웹캠 없이 가짜 fruit_ninja 모듈로 main.py의 손 입력 종료 처리를 테스트한다."""

import sys
import types

import main
from finger_slash_game.input_manager import CameraLostError


class FakeStream:
    """start()와 with 블록만 흉내 내는 가짜 WebcamStream."""

    def __init__(self, fail=False):
        self.fail = fail

    def start(self):
        if self.fail:
            raise RuntimeError("camera 0 could not be opened")
        return self

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def _fake_library(monkeypatch, fail_open=False):
    """sys.modules에 가짜 fruit_ninja를 넣는다."""
    lib = types.SimpleNamespace(WebcamStream=lambda: FakeStream(fail_open), HandDetector=lambda mode: FakeStream())
    monkeypatch.setitem(sys.modules, "fruit_ninja", lib)


def test_camera_that_cannot_open_exits_with_message(monkeypatch, capsys):
    """카메라를 열 수 없으면 --input mouse 안내 후 1을 반환하는지 확인한다."""
    _fake_library(monkeypatch, fail_open=True)
    assert main.main([]) == 1
    assert "--input mouse" in capsys.readouterr().err


def test_camera_lost_during_game_exits_with_message(monkeypatch, capsys):
    """게임 도중 CameraLostError가 나면 안내 후 1을 반환하는지 확인한다."""
    _fake_library(monkeypatch)

    def lose_camera(**kwargs):
        raise CameraLostError("웹캠 연결이 끊겼습니다")

    monkeypatch.setattr(main, "run", lose_camera)
    assert main.main([]) == 1
    assert "웹캠 연결을 확인하세요" in capsys.readouterr().err
