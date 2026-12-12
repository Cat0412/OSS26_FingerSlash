"""Check hover activation and re-entry against issue #10."""

from math import isclose

from finger_slash_game.hover_button import HoverButton


def test_triggers_once_at_one_second():
    """Activate exactly once after one uninterrupted second."""
    button = HoverButton((0, 0, 10, 10))
    assert not button.update((5, 5), 0.0)
    assert not button.update((5, 5), 0.9)
    assert isclose(button.progress, 0.9)
    assert button.update((5, 5), 1.0)
    assert button.progress == 1.0
    assert not button.update((5, 5), 2.0)


def test_outside_position_restarts_timer():
    """Reset progress when the fingertip leaves the button rectangle."""
    _assert_interruption_requires_full_hover((10, 5))


def test_missing_position_restarts_timer():
    """Reset progress when the fingertip position is missing."""
    _assert_interruption_requires_full_hover(None)


def _assert_interruption_requires_full_hover(interruption):
    """Check that another full second is required after an interruption."""
    button = HoverButton((0, 0, 10, 10))
    button.update((5, 5), 0.0)
    button.update((5, 5), 0.5)
    assert not button.update(interruption, 0.5)
    assert button.progress == 0.0
    assert not button.update((5, 5), 1.0)
    assert button.update((5, 5), 2.0)
    assert not button.update(interruption, 2.1)
    assert not button.update((5, 5), 3.0)
    assert button.update((5, 5), 4.0)


def test_delayed_sample_starts_a_new_hover():
    """긴 입력 공백 뒤에는 다시 1초 동안 입력이 이어져야 한다."""
    button = HoverButton((0, 0, 10, 10), max_gap=0.25)
    assert not button.update((5, 5), 0.0)
    assert not button.update((5, 5), 0.2)

    assert not button.update((5, 5), 2.0)
    assert button.progress == 0.0
    for step in range(1, 5):
        assert not button.update((5, 5), 2.0 + step * 0.2)
    assert button.update((5, 5), 3.0)
    assert not button.update((5, 5), 3.1)
