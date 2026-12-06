import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

from finger_slash_game.game import run  # noqa: E402


def test_run_stops_after_max_frames():
    assert run(max_frames=3) == 3
