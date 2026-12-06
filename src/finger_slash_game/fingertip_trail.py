"""Store and smooth recent fingertip positions."""

from collections import deque
from itertools import islice


class FingertipTrail:
    """Keep raw positions and provide a moving average over recent points."""

    def __init__(self, capacity=10, window=3):
        """Set the maximum retained points and moving-average window.

        Args:
            capacity: Maximum number of recent positions to retain.
            window: Maximum number of points used in each average.

        Raises:
            ValueError: If capacity or window is less than one.
        """
        if capacity < 1 or window < 1:
            raise ValueError("capacity and window must be positive")
        self._positions = deque(maxlen=capacity)
        self._window = window

    def update(self, position):
        """Append an (x, y) position, or clear the trail when it is None."""
        if position is None:
            self._positions.clear()
        else:
            self._positions.append(position)

    def raw_positions(self):
        """Return the retained positions from oldest to newest."""
        return list(self._positions)

    def smoothed_positions(self):
        """Return averages of each point and up to window - 1 prior points."""
        result = []
        for end in range(1, len(self._positions) + 1):
            start = max(0, end - self._window)
            points = list(islice(self._positions, start, end))
            result.append(tuple(sum(axis) / len(points) for axis in zip(*points)))
        return result
