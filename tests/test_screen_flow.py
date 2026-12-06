"""Exercise screen flow with injected rules and temporary score storage."""

from dataclasses import dataclass
from pathlib import Path
from unittest.mock import Mock

import pytest

from finger_slash_game.screen_flow import Screen, ScreenFlow


@dataclass
class Game:
    """Supply mutable fake game rules for the transition tests."""

    score: int = 0
    lives: int = 3
    game_over: bool = False


@pytest.fixture
def new_game():
    """Build fake game states and count how often the flow asks for one."""
    return Mock(side_effect=Game)


def test_starts_only_on_button_activation(new_game):
    """Keep the start screen until the start button fires."""
    flow = ScreenFlow(new_game, Mock(return_value=10), Mock())
    flow.update()
    assert flow.screen is Screen.START
    assert flow.high_score == 10
    new_game.assert_not_called()

    flow.update(button_activated=True)
    assert flow.screen is Screen.PLAYING
    new_game.assert_called_once_with()


@pytest.mark.parametrize("score", [15, 5, 10])
def test_game_over_updates_score_once(new_game, tmp_path, score):
    """Persist a record once and leave the previous file intact otherwise."""
    path = tmp_path / "highscore.json"
    path.write_text("10", encoding="utf-8")

    def save_score(value, filename):
        """Simulate the score service using the path passed in by the flow."""
        destination = Path(filename)
        if value <= int(destination.read_text(encoding="utf-8")):
            return False
        destination.write_text(str(value), encoding="utf-8")
        return True

    save = Mock(side_effect=save_score)
    flow = ScreenFlow(new_game, Mock(return_value=10), save, str(path))
    flow.update(button_activated=True)
    flow.game.score = score
    flow.game.game_over = True
    flow.update()
    flow.update()

    assert flow.screen is Screen.GAME_OVER
    assert flow.new_record is (score > 10)
    assert flow.high_score == max(10, score)
    assert path.read_text(encoding="utf-8") == str(max(10, score))
    save.assert_called_once_with(score, str(path))


def test_restart_replaces_game_once(new_game):
    """Use a fresh state on restart and ignore a repeated activation in play."""
    flow = ScreenFlow(new_game, Mock(return_value=0), Mock(return_value=True))
    flow.update(button_activated=True)
    previous = flow.game
    previous.score, previous.lives, previous.game_over = 15, 0, True
    flow.update()
    new_game.reset_mock()

    flow.update(button_activated=True)
    flow.update(button_activated=True)
    assert flow.screen is Screen.PLAYING
    assert flow.game is not previous
    assert (flow.game.score, flow.game.lives) == (0, 3)
    assert not flow.new_record
    new_game.assert_called_once_with()
