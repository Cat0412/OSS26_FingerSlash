"""Exercise screen flow with actual button input and temporary score storage."""

import json
from dataclasses import dataclass
from pathlib import Path
from unittest.mock import Mock

import pytest

from finger_slash_game.hover_button import HoverButton
from finger_slash_game.screen_flow import Screen, ScreenFlow


@dataclass
class Game:
    """Supply mutable fake game rules for transition tests."""

    score: int = 0
    lives: int = 3
    game_over: bool = False


def test_starts_after_one_second_hover():
    """Use real hover activation and verify a game is created only at 1s."""
    new_game = Mock(side_effect=Game)
    flow = ScreenFlow(new_game, lambda _: 10, Mock())
    assert flow.high_score == 10
    button = HoverButton((10, 20, 100, 40))
    for now in (0.0, 0.9):
        flow.update(button.update((50, 40), now))
        assert flow.screen is Screen.START
    new_game.assert_not_called()
    flow.update(button.update((50, 40), 1.0))
    assert flow.screen is Screen.PLAYING
    new_game.assert_called_once_with()


@pytest.mark.parametrize("score", [15, 5, 10])
def test_game_over_updates_score_once(tmp_path, score):
    """Write a JSON record only for a higher score and preserve existing bytes."""
    path = tmp_path / "highscore.json"
    original = '{"score":10,"date":"2026-12-06"}'
    path.write_text(original, encoding="utf-8")

    def save_score(value, filename):
        """Simulate the public score API using its JSON file format."""
        destination = Path(filename)
        if value <= json.loads(destination.read_text(encoding="utf-8"))["score"]:
            return False
        destination.write_text(json.dumps({"score": value, "date": "2026-12-07"}), encoding="utf-8")
        return True

    save = Mock(side_effect=save_score)
    flow = ScreenFlow(Game, lambda _: 10, save, str(path))
    flow.update(button_activated=True)
    flow.game.score, flow.game.game_over = score, True
    for _ in range(2):
        flow.update()
    assert flow.screen is Screen.GAME_OVER
    assert flow.new_record is (score > 10)
    assert flow.high_score == max(10, score)
    stored = path.read_text(encoding="utf-8")
    expected = json.dumps({"score": score, "date": "2026-12-07"}) if score > 10 else original
    assert stored == expected
    save.assert_called_once_with(score, str(path))


def test_restart_replaces_game_once():
    """Use one fresh state on restart and ignore repeated activation in play."""
    new_game = Mock(side_effect=Game)
    flow = ScreenFlow(new_game, lambda _: 0, Mock(return_value=True))
    flow.update(button_activated=True)
    previous = flow.game
    previous.score, previous.lives, previous.game_over = 15, 0, True
    flow.update()
    new_game.reset_mock()
    for _ in range(2):
        flow.update(button_activated=True)
    assert flow.screen is Screen.PLAYING
    assert flow.game is not previous
    assert (flow.game.score, flow.game.lives) == (0, 3)
    assert not flow.new_record
    new_game.assert_called_once_with()
