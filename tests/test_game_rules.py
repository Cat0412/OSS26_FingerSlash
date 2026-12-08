import pytest

from finger_slash_game.game_rules import GameRules


def test_new_game_and_first_fruit():
    game = GameRules()
    assert (game.score, game.lives, game.game_over) == (0, 3, False)
    game.apply("fruit", sliced=True, now=0)
    assert (game.score, game.lives) == (1, 3)


def test_bomb_costs_a_life_only_when_sliced():
    game = GameRules()
    game.apply("bomb", sliced=False, now=0)
    assert (game.score, game.lives) == (0, 3)
    game.apply("bomb", sliced=True, now=1)
    assert (game.score, game.lives) == (0, 2)


def test_three_missed_fruits_end_game_and_freeze_state():
    game = GameRules()
    for now in range(3):
        game.apply("fruit", sliced=False, now=now)
    assert (game.score, game.lives, game.game_over) == (0, 0, True)
    game.apply("fruit", sliced=True, now=3)
    game.apply("bomb", sliced=True, now=4)
    assert (game.score, game.lives, game.game_over) == (0, 0, True)


@pytest.mark.parametrize("last_time, expected", [(0.9, 5), (1.0, 5), (1.01, 3)])
def test_combo_window(last_time, expected):
    game = GameRules()
    for now in (0, 0.5, last_time):
        game.apply("fruit", sliced=True, now=now)
    assert game.score == expected


def test_expired_fruit_does_not_discard_recent_hits_or_reuse_a_combo():
    game = GameRules()
    for now in (0, 0.8, 1.1, 1.2):
        game.apply("fruit", sliced=True, now=now)
    assert game.score == 6
    game.apply("fruit", sliced=True, now=1.3)
    assert game.score == 7


def test_unknown_kind_preserves_state():
    game = GameRules()
    with pytest.raises(ValueError):
        game.apply("stone", sliced=True, now=0)
    assert (game.score, game.lives) == (0, 3)
