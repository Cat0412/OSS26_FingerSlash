"""창이나 실제 마우스 없이 마우스 입력을 테스트한다."""

from finger_slash_game.input_manager import MouseInput


def test_pressed_button_returns_screen_position():
    """버튼을 누르는 동안 주입한 픽셀 좌표를 반환하는지 확인한다."""
    mouse = MouseInput(lambda: (True, (100, 200)))
    assert mouse.get_position() == (100, 200)


def test_releasing_button_clears_position():
    """호출할 때마다 상태를 새로 읽고 버튼을 떼면 입력을 지우는지 확인한다."""
    states = iter([(True, (100, 200)), (False, (101, 201))])
    mouse = MouseInput(states.__next__)

    assert mouse.get_position() == (100, 200)
    assert mouse.get_position() is None
