"""Expose mouse input through the game's position interface."""

from collections.abc import Callable
from typing import Protocol

Position = tuple[int, int]
MouseState = tuple[bool, Position]


class PositionInput(Protocol):
    """Provide the current position from a mouse or hand input source."""

    def get_position(self) -> Position | None:
        """Return screen-pixel coordinates, or None when input is absent."""
        ...


class MouseInput:
    """Report a mouse position only while the left button is held."""

    def __init__(self, read_state: Callable[[], MouseState]) -> None:
        """Accept a reader that returns the left-button state and position."""
        self._read_state = read_state

    def get_position(self) -> Position | None:
        """Read the latest mouse state and return any active position."""
        pressed, position = self._read_state()
        return position if pressed else None
