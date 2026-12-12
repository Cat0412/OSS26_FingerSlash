"""창이나 실제 마우스 없이 마우스 입력을 테스트한다."""

import numpy as np

from finger_slash_game.input_manager import HandInput, MouseInput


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


class FakeStream:
    """frame_id와 read()만 가진 가짜 웹캠 스트림."""

    def __init__(self):
        self.frame_id = 0
        self.frame = None

    def push(self, frame):
        self.frame = frame
        self.frame_id += 1

    def read(self):
        return self.frame


class FakeDetector:
    """정해 둔 랜드마크를 돌려주고 호출 횟수를 센다."""

    def __init__(self, landmarks):
        self.landmarks = landmarks
        self.calls = 0

    def detect(self, frame):
        self.calls += 1
        return self.landmarks


def test_hand_input_maps_index_tip_to_screen():
    """검지 끝(8번)을 화면 픽셀 좌표로 바꾸고, 손이 사라지면 None인지 확인한다."""
    stream, det = FakeStream(), FakeDetector([(0.0, 0.0)] * 8 + [(0.5, 0.25)] + [(0.0, 0.0)] * 12)
    hand = HandInput(stream, det, 1280, 720)
    assert hand.get_position() is None  # 첫 프레임 전
    stream.push(np.zeros((4, 4, 3), np.uint8))
    assert hand.get_position() == (640, 180)
    assert hand.frame is stream.frame
    det.landmarks = None  # 손이 사라짐
    stream.push(np.zeros((4, 4, 3), np.uint8))
    assert hand.get_position() is None


def test_hand_input_detects_once_per_frame_and_clamps():
    """같은 프레임은 다시 검출하지 않고, 화면 밖 좌표는 화면 끝으로 제한하는지 확인한다."""
    stream, det = FakeStream(), FakeDetector([(1.5, -0.2)] * 21)
    hand = HandInput(stream, det, 100, 50)
    stream.push(np.zeros((4, 4, 3), np.uint8))
    first = hand.get_position()
    assert hand.get_position() == first
    assert det.calls == 1
    assert first == (99, 0)
