"""GameSession을 연결한 게임 루프를 가짜 입력과 고정 dt로 검증한다."""

import json
import os

import pygame
import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

from finger_slash_game import game, play_session  # noqa: E402
from finger_slash_game.difficulty import Difficulty  # noqa: E402


class FakePlayer:
    """메뉴에서는 버튼 위에 머물고, 첫 게임에서는 가장 오래된 물체를 좌우로 가른다."""

    def __init__(self) -> None:
        """만들어진 GameSession 목록과 재시작 직후 상태 기록을 비워 둔다."""
        self.sessions: list[play_session.GameSession] = []
        self.restarted: tuple[float, int] | None = None
        self._side = 60

    def new_game(self, *args) -> play_session.GameSession:
        """실제 GameSession을 만들어 기록한다."""
        self.sessions.append(play_session.GameSession(*args))
        return self.sessions[-1]

    def get_position(self) -> tuple[int, int] | None:
        """현재 상태에 맞는 입력 위치를 반환한다."""
        if not self.sessions or self.sessions[-1].game_over:
            return pygame.Rect(game.BUTTON).center
        session = self.sessions[-1]
        if len(self.sessions) == 2:  # 재시작 후 첫 PLAYING 프레임의 상태만 기록하고 손을 뗀다
            self.restarted = self.restarted or (session.elapsed, len(session.active))
            return None
        if not session.active:
            return None
        target = session.active[0]
        self._side = -self._side  # 프레임마다 120px 이동 → 최소 베기 속도보다 훨씬 빠름
        return round(target.x + self._side), round(target.y)


def _play(monkeypatch, tmp_path, frames: int) -> FakePlayer:
    """가짜 입력으로 run을 돌리고 입력 객체를 돌려준다."""
    player = FakePlayer()
    monkeypatch.setattr(game, "GameSession", player.new_game)
    path = str(tmp_path / "highscore.json")
    assert game.run(frames, score_path=path, seed=3, position_input=player, fixed_dt=1 / game.FPS) == frames
    return player


def test_300_frames_with_fixed_seed(monkeypatch, tmp_path):
    """고정 시드와 가짜 입력으로 300프레임이 예외 없이 끝난다."""
    player = _play(monkeypatch, tmp_path, 300)
    assert player.sessions and player.sessions[0].elapsed > 0


@pytest.fixture
def bomb_game(monkeypatch, tmp_path) -> FakePlayer:
    """처음 1초는 과일만, 이후에는 폭탄만 0.3초마다 발사해 시작→게임 오버→재시작까지 진행한다."""
    monkeypatch.setattr(
        play_session, "difficulty", lambda elapsed: Difficulty(0.3, 1.0, 0.0 if elapsed < 1 else 1.0)
    )
    return _play(monkeypatch, tmp_path, 300)


def test_slicing_three_bombs_ends_game_and_saves_score(bomb_game, tmp_path):
    """과일을 벤 뒤 폭탄 3개를 베면 GAME_OVER가 되고 점수가 저장된다."""
    first = bomb_game.sessions[0]
    assert first.game_over and first.score > 0
    saved = json.loads((tmp_path / "highscore.json").read_text(encoding="utf-8"))
    assert saved["score"] == first.score


def test_restart_creates_fresh_session(bomb_game):
    """GAME_OVER에서 RESTART를 누르면 경과 0초, 물체 0개인 새 게임이 시작된다."""
    assert len(bomb_game.sessions) == 2
    assert bomb_game.sessions[1] is not bomb_game.sessions[0]
    assert bomb_game.restarted == (0.0, 0)
