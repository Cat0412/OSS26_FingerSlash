"""Detect a continuous fingertip hover over a rectangular button."""


class HoverButton:
    """Trigger once per continuous stay inside a rectangular region."""

    def __init__(self, bounds, duration=1.0, *, max_gap=None):
        """Configure the button region and required hover time.

        Args:
            bounds: Region as (left, top, width, height).
            duration: Seconds of uninterrupted hover required to activate.
            max_gap: Maximum seconds between samples, or None for no limit.

        Raises:
            ValueError: If duration or a supplied max_gap is not positive.
        """
        if duration <= 0:
            raise ValueError("duration must be positive")
        if max_gap is not None and max_gap <= 0:
            raise ValueError("max_gap must be positive")
        self._bounds = bounds
        self._duration = duration
        self._max_gap = max_gap
        self._last_sample = None
        self._entered_at = None
        self.progress = 0.0

    def update(self, position, now):
        """Update progress, restarting hover after a gap that exceeds max_gap.

        Args:
            position: Fingertip as (x, y), or None when input is missing.
            now: Monotonic timestamp in seconds.

        Returns:
            Whether the button activated during this update.
        """
        if (
            self._max_gap is not None
            and self._last_sample is not None
            and now - self._last_sample > self._max_gap
        ):
            self._entered_at = None
            self.progress = 0.0
        self._last_sample = now

        if position is None or not self._contains(position):
            self._entered_at = None
            self.progress = 0.0
            return False

        if self._entered_at is None:
            self._entered_at = now
        previous = self.progress
        self.progress = min(1.0, (now - self._entered_at) / self._duration)
        return previous < 1.0 and self.progress == 1.0

    def _contains(self, position):
        """Include the left and top edges, exclude the right and bottom."""
        x, y = position
        left, top, width, height = self._bounds
        return left <= x < left + width and top <= y < top + height
