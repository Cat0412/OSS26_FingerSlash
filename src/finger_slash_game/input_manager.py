"""게임의 위치 입력 인터페이스로 마우스 입력과 손(웹캠) 입력을 제공한다."""

from collections.abc import Callable
from typing import Protocol

from finger_slash_game.slicing import track_fingertip

Position = tuple[int, int]
MouseState = tuple[bool, Position]


class PositionInput(Protocol):
    """마우스나 손 입력 소스의 현재 위치를 제공한다."""

    def get_position(self) -> Position | None:
        """화면 픽셀 좌표를 반환하며, 입력이 없으면 None을 반환한다."""
        ...


class MouseInput:
    """왼쪽 버튼을 누르는 동안에만 마우스 위치를 반환한다."""

    def __init__(self, read_state: Callable[[], MouseState]) -> None:
        """왼쪽 버튼 상태와 위치를 반환하는 함수를 받는다."""
        self._read_state = read_state

    def get_position(self) -> Position | None:
        """최신 마우스 상태를 읽고 입력이 있으면 위치를 반환한다."""
        pressed, position = self._read_state()
        return position if pressed else None


INDEX_TIP = 8  # MediaPipe Hand Landmarker의 검지 끝 번호


class HandInput:
    """웹캠 프레임에서 검지 끝을 찾아 화면 픽셀 좌표로 반환한다.

    FingerReader 라이브러리(fruit_ninja)의 WebcamStream·HandDetector처럼
    ``frame_id``·``read()``를 가진 스트림과 ``detect(frame)``을 가진 검출기를 받는다.
    새 프레임이 들어왔을 때만 검출하고, 그 사이에는 직전 결과를 그대로 반환한다.

    Attributes:
        frame: 마지막으로 검출한 RGB 프레임. 아직 없으면 None. 배경 그리기에 쓴다.
    """

    def __init__(self, stream, detector, width: int, height: int) -> None:
        """스트림, 검출기, 화면 크기(픽셀)를 받는다."""
        self._stream = stream
        self._detector = detector
        self._size = (width, height)
        self._last_id = 0
        self._position: Position | None = None
        self.frame = None

    def get_position(self) -> Position | None:
        """새 프레임이면 검지 끝을 검출해 화면 좌표로 바꾸고, 손이 없으면 None을 반환한다."""
        frame_id = self._stream.frame_id  # read()보다 먼저 읽어야 프레임을 건너뛰지 않는다
        if frame_id == self._last_id:
            return self._position
        self._last_id = frame_id
        self.frame = self._stream.read()
        landmarks = None if self.frame is None else self._detector.detect(self.frame)
        if landmarks is None:
            self._position = None
        else:
            x, y = landmarks[INDEX_TIP]
            self._position = track_fingertip(x, y, *self._size)
        return self._position
