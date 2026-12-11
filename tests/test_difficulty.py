import pytest

from finger_slash_game.difficulty import MAX_BOMB_CHANCE, MAX_SPEED, MIN_INTERVAL, difficulty


@pytest.mark.parametrize("elapsed", [0, 29.9])
def test_stage_one(elapsed):
    assert difficulty(elapsed) == pytest.approx((1.2, 1.0, 0.15))  # 이슈 #9의 1단계 값


def test_stage_two_is_harder():
    first, second = difficulty(29.9), difficulty(30)
    assert second.interval < first.interval
    assert second.speed > first.speed and second.bomb_chance > first.bomb_chance


def test_never_gets_easier_and_respects_limits():
    levels = [difficulty(t) for t in range(601)]
    for before, after in zip(levels, levels[1:]):
        assert after.interval <= before.interval
        assert after.speed >= before.speed and after.bomb_chance >= before.bomb_chance
    last = levels[-1]
    assert last.interval >= MIN_INTERVAL
    assert last.speed <= MAX_SPEED and last.bomb_chance <= MAX_BOMB_CHANCE
