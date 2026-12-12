"""GameSession을 연결한 게임 루프를 가짜 입력과 고정 dt로 검증한다.

구성:
    FakePlayer: 메뉴 버튼 체류와 물체 베기를 흉내 내는 PositionInput.
    _play(), bomb_game: game.run을 돌리는 도우미와 폭탄만 나오게 바꾼 픽스처.
    FalsyInput: 거짓으로 평가되지만 호출 횟수를 세는 PositionInput.
    test_*: 300프레임 무사 종료, 폭탄 3개로 게임 오버·점수 저장, 재시작 초기화,
        거짓으로 평가되는 주입 입력도 입력 소스로 쓰이는지를 확인한다.

game.run, play_session.GameSession, difficulty.Difficulty를 사용한다.
"""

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
        """메뉴면 버튼 중심, 첫 게임이면 가장 오래된 물체 좌우, 그 밖에는 None을 반환한다."""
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
    """가짜 입력과 고정 시드·dt로 run을 돌린다.

    Args:
        monkeypatch: GameSession 생성을 가로챌 pytest 픽스처.
        tmp_path: 최고 점수 파일을 둘 임시 폴더.
        frames: 돌릴 프레임 수.

    Returns:
        만들어진 세션 기록을 가진 FakePlayer.
    """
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


class FalsyInput:
    """bool()이 False인 주입 입력. run이 get_position을 몇 번 불렀는지 센다."""

    def __init__(self) -> None:
        """호출 횟수를 0으로 둔다."""
        self.calls = 0

    def __bool__(self) -> bool:
        """참/거짓으로 입력 소스를 고르던 코드에서 무시되도록 항상 False를 반환한다."""
        return False

    def get_position(self) -> tuple[int, int] | None:
        """호출 횟수를 늘리고 손이 없는 것처럼 None을 반환한다."""
        self.calls += 1
        return None


def test_falsy_position_input_is_still_used(tmp_path):
    """거짓으로 평가되는 입력을 주입해도 마우스 대신 그 입력을 매 프레임 읽는다."""
    falsy = FalsyInput()
    path = str(tmp_path / "highscore.json")
    game.run(3, mouse_input=True, score_path=path, position_input=falsy, fixed_dt=1 / game.FPS)
    assert falsy.calls == 3
