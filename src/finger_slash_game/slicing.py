"""손끝 좌표를 화면 좌표로 바꾸고 과일을 베었는지 판정하는 함수."""

import numpy as np


def track_fingertip(x: float, y: float, width: int, height: int) -> tuple[int, int]:
    """Convert normalized fingertip coordinates to screen coordinates.

    Coordinates outside 0 to 1 are clamped to the nearest screen edge
    pixel, so the result is always inside the screen.

    Args:
        x (float): Normalized horizontal coordinate (0 to 1).
        y (float): Normalized vertical coordinate (0 to 1).
        width (int): Game screen width in pixels.
        height (int): Game screen height in pixels.

    Returns:
        tuple[int, int]: Fingertip position in screen pixels.

    Raises:
        ValueError: If x or y is NaN or infinite, or if width or height
            is not positive.

    Examples:
        >>> track_fingertip(0.5, 0.5, 1280, 720)
        (640, 360)
        >>> track_fingertip(1.2, -0.1, 1280, 720)
        (1279, 0)
    """
    if not (np.isfinite(x) and np.isfinite(y)):
        raise ValueError("x and y must be finite numbers")
    if width <= 0 or height <= 0:
        raise ValueError("width and height must be positive")

    # 곱하기 전에 0~1로 제한해 큰 유한 값(예: 1e308)이 inf가 되지 않게 하고,
    # 버림 후 마지막 픽셀(width - 1)로 제한해 x=1.0이 화면 밖으로 나가지 않게 함
    x = min(max(x, 0.0), 1.0)
    y = min(max(y, 0.0), 1.0)
    px = min(int(x * width), width - 1)
    py = min(int(y * height), height - 1)
    return (px, py)


def detect_slice(
    previous: tuple[float, float],
    current: tuple[float, float],
    center: tuple[float, float],
    radius: float,
    min_speed: float,
) -> bool:
    """Determine whether a fingertip movement slices an object.

    Args:
        previous (tuple[float, float]): Previous fingertip position.
        current (tuple[float, float]): Current fingertip position.
        center (tuple[float, float]): Center of the fruit or bomb.
        radius (float): Object collision radius.
        min_speed (float): Minimum fingertip movement per frame.

    Returns:
        bool: True if the movement intersects the object fast enough.

    Raises:
        ValueError: If radius or minimum speed is invalid.

    Examples:
        >>> detect_slice((0, 50), (100, 50), (50, 50), 20, 10)
        True
    """
    if not np.isfinite(radius) or radius <= 0:
        raise ValueError("radius must be a positive finite number")
    if not np.isfinite(min_speed) or min_speed < 0:
        raise ValueError("min_speed must be a non-negative finite number")

    start = np.asarray(previous, dtype=float)
    end = np.asarray(current, dtype=float)
    point = np.asarray(center, dtype=float)

    segment = end - start
    length_sq = float(np.dot(segment, segment))
    if np.sqrt(length_sq) < min_speed:
        return False

    # 손이 멈춘 경우(길이 0)는 0으로 나누지 않고 시작점과의 거리로 판정
    if length_sq == 0.0:
        t = 0.0
    else:
        t = float(np.clip(np.dot(point - start, segment) / length_sq, 0.0, 1.0))
    closest = start + t * segment
    return bool(np.linalg.norm(point - closest) < radius)
