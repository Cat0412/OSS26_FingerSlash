from itertools import islice
from random import Random

import pytest

from finger_slash_game.fruit_physics import FRUIT_RADII, RADIUS, Projectile, launch, launches


@pytest.mark.parametrize("dt, steps", [(0.5, 1), (0.01, 50)])
def test_trajectory(dt, steps):
    obj = Projectile(100, 700, 50, -600, "fruit")
    for _ in range(steps):
        obj.update(dt)
    assert (obj.x, obj.y, obj.vx, obj.vy) == pytest.approx(
        (125, 525, 50, -100), abs=1e-6, rel=0
    )


def test_seeded_launches():
    first = list(islice(launches(1280, 720, seed=7), 20))
    replay = launches(1280, 720, seed=7)
    for obj in first:
        assert vars(obj) == vars(next(replay))
        assert 0 <= obj.x < 1280 and obj.y - obj.radius >= 720
        assert obj.vy < 0 and not obj.has_fallen(720)
    assert {obj.kind for obj in first} == {"fruit", "bomb"}
    for field in ("x", "vx", "vy"):
        assert len({getattr(obj, field) for obj in first}) > 1


@pytest.mark.parametrize("dy, vy, fallen", [(1, -1, False), (1, 0, False),
                                           (0, 1, False), (1, 1, True)])
def test_fall_boundary(dy, vy, fallen):
    y = 720 + RADIUS + dy
    assert Projectile(10, y, 0, vy, "fruit").has_fallen(720) is fallen


def test_slice_removes_only_target_once():
    twin = Projectile(10, 100, 0, 10, "fruit")
    target = Projectile(10, 100, 0, 10, "fruit")
    active = [twin, target]
    assert target.slice(active)
    assert active == [twin]
    assert not target.slice(active)
    target.update(2)
    assert target.y - target.radius > 720
    assert not target.has_fallen(720)
    with pytest.raises(ValueError):
        twin.slice([])
    assert not twin.sliced


def test_launch_bomb_chance_and_speed():
    rng = Random(7)
    objs = [launch(rng, 1280, 720, speed=2, bomb_chance=0) for _ in range(200)]
    assert {obj.kind for obj in objs} == {"fruit"}
    assert all(abs(obj.vx) <= 360 and -1500 <= obj.vy <= -1000 for obj in objs)


@pytest.mark.parametrize("speed, bomb_chance", [(0, 0.5), (-1, 0.5), (1, -0.1), (1, 1.1)])
def test_launch_rejects_bad_values(speed, bomb_chance):
    with pytest.raises(ValueError):
        launch(Random(7), 1280, 720, speed, bomb_chance)


def test_fruit_radius_matches_its_type_and_apple_is_smallest():
    rng = Random(3)
    fruits = [launch(rng, 1280, 720, bomb_chance=0) for _ in range(60)]
    assert {f.fruit for f in fruits} == set(FRUIT_RADII)
    assert all(f.radius == FRUIT_RADII[f.fruit] and f.y == 720 + f.radius for f in fruits)
    assert FRUIT_RADII["apple"] == 40 < FRUIT_RADII["orange"] < FRUIT_RADII["watermelon"]


def test_bomb_keeps_default_radius():
    bomb = launch(Random(3), 1280, 720, bomb_chance=1)
    assert (bomb.kind, bomb.fruit, bomb.radius) == ("bomb", None, RADIUS)
