import pytest

from finger_slash_game.fruit_physics import RADIUS, Projectile
from finger_slash_game.play_session import MIN_SLICE_SPEED, SPAWN_INTERVAL, GameSession

SWIPE = ((540, 360), (740, 360))  # (640, 360)을 지나는 이동


class Still(Projectile):
    def update(self, dt):  # 중력 없이 제자리에 있는 물체
        pass


@pytest.mark.parametrize("frames", [2, 30, 60])  # 1.2초 한 프레임이면 발사 직후 화면 아래로 떨어짐
def test_new_session_spawns_after_interval(frames):
    game = GameSession(seed=7)
    assert (game.elapsed, game.active, game.score, game.lives) == (0.0, [], 0, 3)
    for _ in range(frames):
        game.update(SPAWN_INTERVAL / frames, None, None)
    assert len(game.active) == 1


@pytest.mark.parametrize("previous, current", [SWIPE, (None, SWIPE[1]), (SWIPE[0], None)])
def test_slice_fruit_needs_both_positions(previous, current):
    game = GameSession()
    fruit = Projectile(640, 360, 0, 0, "fruit")
    game.active.append(fruit)
    game.update(0.01, previous, current)
    sliced = previous is not None and current is not None
    assert game.score == sliced and (fruit in game.active) is not sliced


def test_fallen_fruit_costs_a_life_and_is_removed():
    game = GameSession()
    game.active.append(Projectile(640, 720 + RADIUS + 1, 0, 100, "fruit"))
    game.update(0.01, None, None)
    assert (game.lives, game.active) == (2, [])


def test_three_sliced_bombs_end_game_and_freeze_state():
    game = GameSession(seed=7)
    game.active += [Still(640, 360, 0, 0, "bomb") for _ in range(3)] + [Still(640, 360, 0, 0, "fruit")]
    game.update(0.01, *SWIPE)  # 같은 프레임: 폭탄 3개 뒤 과일
    assert game.game_over and (game.lives, game.score) == (0, 0)
    before = (game.elapsed, list(game.active), game.score)
    game.update(SPAWN_INTERVAL, *SWIPE)
    assert (game.elapsed, game.active, game.score) == before


@pytest.mark.parametrize("fps", [30, 60])
@pytest.mark.parametrize("factor, sliced", [(0.5, False), (2, True)])
def test_slice_does_not_depend_on_frame_rate(fps, factor, sliced):
    game = GameSession()
    game.active.append(Still(640, 360, 0, 0, "fruit"))
    dt, step = 1 / fps, MIN_SLICE_SPEED * factor / fps
    x = 540.0
    while x < 740 and not game.score:  # 0.8초 이내라 새 물체는 발사되지 않음
        game.update(dt, (x, 360), (x + step, 360))
        x += step
    assert game.score == sliced


def test_seed_reproduces_session():
    games = [GameSession(seed=7), GameSession(seed=7)]
    for game in games:
        for _ in range(180):
            game.update(1 / 60, (0, 600), (1280, 600))
    first, second = games
    assert [vars(obj) for obj in first.active] == [vars(obj) for obj in second.active]
    assert (first.score, first.lives) == (second.score, second.lives) != (0, 3)
