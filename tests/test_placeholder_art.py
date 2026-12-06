import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame  # noqa: E402
import pytest  # noqa: E402

from finger_slash_game.placeholder_art import (  # noqa: E402
    FRUIT_DRAWERS,
    make_background,
    make_bomb,
    make_fruit,
)


def assert_round_sprite(surf, size):
    assert surf.get_size() == (size, size)
    assert surf.get_flags() & pygame.SRCALPHA
    for corner in ((0, 0), (size - 1, 0), (0, size - 1), (size - 1, size - 1)):
        assert surf.get_at(corner).a == 0
    assert surf.get_at((size // 2, size // 2)).a == 255


@pytest.mark.parametrize("kind", sorted(FRUIT_DRAWERS))
def test_make_fruit_is_round_transparent_sprite(kind):
    assert_round_sprite(make_fruit(kind, 40), 80)


def test_make_fruit_rejects_unknown_kind():
    with pytest.raises(ValueError):
        make_fruit("banana", 40)


@pytest.mark.parametrize("radius", [0, -5])
def test_make_fruit_rejects_bad_radius(radius):
    with pytest.raises(ValueError):
        make_fruit("apple", radius)


def test_make_bomb_is_round_transparent_sprite():
    assert_round_sprite(make_bomb(40), 80)


def test_make_bomb_rejects_bad_radius():
    with pytest.raises(ValueError):
        make_bomb(0)


def test_make_background_fills_window():
    surf = make_background(800, 600)
    assert surf.get_size() == (800, 600)
    assert surf.get_flags() & pygame.SRCALPHA
    assert surf.get_at((0, 0)).a == 255
    assert surf.get_at((799, 599)).a == 255


@pytest.mark.parametrize("size", [(0, 600), (800, -1)])
def test_make_background_rejects_bad_size(size):
    with pytest.raises(ValueError):
        make_background(*size)
