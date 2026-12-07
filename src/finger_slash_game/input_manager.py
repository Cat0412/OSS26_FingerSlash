"""게임의 위치 입력 인터페이스로 마우스 입력을 제공한다."""

from collections.abc import Callable
from typing import Protocol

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
