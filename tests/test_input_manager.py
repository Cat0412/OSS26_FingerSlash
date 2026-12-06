"""Test mouse input without a window or a physical mouse."""

from finger_slash_game.input_manager import MouseInput


def test_pressed_button_returns_screen_position():
    """Expose the injected pixel coordinates while the button is held."""
    mouse = MouseInput(lambda: (True, (100, 200)))
    assert mouse.get_position() == (100, 200)


def test_releasing_button_clears_position():
    """Read fresh state on each call and clear input after release."""
    states = iter([(True, (100, 200)), (False, (101, 201))])
    mouse = MouseInput(states.__next__)

    assert mouse.get_position() == (100, 200)
    assert mouse.get_position() is None
