"""Check the fingertip trail against issue #6."""

from finger_slash_game.fingertip_trail import FingertipTrail


def test_retains_latest_ten_points():
    """Drop the two oldest points when twelve positions are received."""
    trail = FingertipTrail()
    for x in range(12):
        trail.update((x, 0))
    assert trail.raw_positions() == [(x, 0) for x in range(2, 12)]


def test_smoothing_preserves_raw_points_and_handles_one_point():
    """Average recent points while keeping the original coordinates intact."""
    trail = FingertipTrail(window=3)
    trail.update((0, 3))
    assert trail.smoothed_positions() == [(0, 3)]
    trail.update((3, 6))
    trail.update((6, 9))
    assert trail.smoothed_positions()[-1] == (3, 6)
    assert trail.raw_positions() == [(0, 3), (3, 6), (6, 9)]


def test_missing_input_clears_trail():
    """Clear both views of the trail when the fingertip disappears."""
    trail = FingertipTrail()
    trail.update((1, 2))
    trail.update(None)
    assert trail.raw_positions() == []
    assert trail.smoothed_positions() == []
