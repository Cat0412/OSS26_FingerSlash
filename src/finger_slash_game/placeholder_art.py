"""임시 플레이스홀더 그림. 최종 아트(#12)로 교체할 예정이다.

이미지 파일 없이 pygame.draw로만 그린다. 호출하는 쪽은 make_fruit만
쓰면 되므로, 나중에 FRUIT_DRAWERS의 값을 이미지를 불러오는 함수로
바꾸면 호출 코드는 고치지 않아도 된다.

assets/images의 placeholder PNG는 tools/generate_placeholders.py가
이 모듈로 만든다. PNG를 다시 만들 때 쓰므로 지우지 않는다.
"""

import pygame


def _new_surface(radius):
    """2*radius 크기의 투명한 정사각형 Surface를 만든다."""
    if not isinstance(radius, int) or radius <= 0:
        raise ValueError(f"radius는 양의 정수여야 합니다: {radius!r}")
    return pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)


def _leaf(surf, x, y, size):
    """(x, y)에서 오른쪽 위로 뻗는 잎을 그린다."""
    points = [(x, y), (x + size, y - size), (x + size * 2, y - size // 2),
              (x + size, y)]
    pygame.draw.polygon(surf, (60, 150, 50), points)


def _draw_watermelon(surf, r):
    pygame.draw.circle(surf, (90, 170, 70), (r, r), r)
    width = max(2, r // 8)
    for ratio in (0.35, 0.95, 1.6):
        w = int(r * ratio)
        pygame.draw.ellipse(surf, (25, 90, 35), (r - w // 2, 0, w, 2 * r), width)
    pygame.draw.circle(surf, (25, 90, 35), (r, r), r, max(1, r // 16))


def _draw_orange(surf, r):
    body = int(r * 0.85)
    cy = r + r // 10
    pygame.draw.circle(surf, (245, 140, 20), (r, cy), body)
    for dx, dy in ((-0.4, -0.2), (0.3, -0.35), (0.45, 0.25), (-0.2, 0.45),
                   (0.05, 0.05), (-0.5, 0.3)):
        pos = (r + int(dx * body), cy + int(dy * body))
        pygame.draw.circle(surf, (215, 110, 10), pos, max(1, r // 20))
    pygame.draw.circle(surf, (255, 200, 120), (r - body // 3, cy - body // 3),
                       max(2, r // 7))
    pygame.draw.circle(surf, (190, 100, 10), (r, cy), body, max(1, r // 16))
    _leaf(surf, r, cy - body + 2, max(3, r // 4))


def _draw_apple(surf, r):
    lobe = int(r * 0.55)
    top = r - r // 10
    for dx in (-lobe // 2, lobe // 2):
        pygame.draw.circle(surf, (205, 30, 40), (r + dx, top), lobe)
    pygame.draw.circle(surf, (205, 30, 40), (r, r + r // 6), int(r * 0.7))
    pygame.draw.ellipse(surf, (250, 150, 150),
                        (r - lobe, top - lobe // 2, lobe // 2, lobe))
    stem_top = (r + r // 10, r // 8)
    pygame.draw.line(surf, (110, 70, 30), (r, top - lobe // 2), stem_top,
                     max(2, r // 10))
    _leaf(surf, stem_top[0], stem_top[1] + r // 6, max(3, r // 5))


FRUIT_DRAWERS = {
    "watermelon": _draw_watermelon,
    "orange": _draw_orange,
    "apple": _draw_apple,
}


def make_fruit(kind, radius):
    """과일 플레이스홀더 그림을 만든다 (임시, #12에서 교체).

    Args:
        kind: 과일 종류. FRUIT_DRAWERS의 키 ("watermelon", "orange",
            "apple") 중 하나.
        radius: 과일 반지름(픽셀). 양의 정수.

    Returns:
        (2*radius, 2*radius) 크기의 투명 배경(SRCALPHA) pygame.Surface.

    Raises:
        ValueError: kind를 모르거나 radius가 양의 정수가 아닐 때.
    """
    if kind not in FRUIT_DRAWERS:
        raise ValueError(f"알 수 없는 과일 종류: {kind!r}")
    surf = _new_surface(radius)
    FRUIT_DRAWERS[kind](surf, radius)
    return surf


def make_bomb(radius):
    """폭탄 플레이스홀더 그림을 만든다 (임시, #12에서 교체).

    Args:
        radius: 폭탄 반지름(픽셀). 양의 정수.

    Returns:
        (2*radius, 2*radius) 크기의 투명 배경(SRCALPHA) pygame.Surface.
        검은 몸통, 하이라이트, 심지, 심지 끝 불꽃을 그린다.

    Raises:
        ValueError: radius가 양의 정수가 아닐 때.
    """
    surf = _new_surface(radius)
    r = radius
    body = int(r * 0.68)
    center = (r - r // 8, r + r // 4)
    pygame.draw.circle(surf, (25, 25, 30), center, body)
    pygame.draw.circle(surf, (110, 110, 120),
                       (center[0] - body // 3, center[1] - body // 3),
                       max(2, body // 5))
    cap = (center[0] + body // 2, center[1] - body + r // 20)
    pygame.draw.circle(surf, (80, 80, 90), cap, max(2, r // 7))
    tip = (int(r * 1.6), int(r * 0.22))
    pygame.draw.lines(surf, (200, 160, 100), False,
                      [cap, (int(r * 1.25), int(r * 0.35)), tip],
                      max(2, r // 12))
    for color, size in (((255, 140, 0), r // 4), ((255, 230, 60), r // 8)):
        size = max(2, size)
        points = [(tip[0] + dx * size, tip[1] + dy * size) for dx, dy in
                  ((0, -1), (0.3, -0.3), (1, 0), (0.3, 0.3), (0, 1),
                   (-0.3, 0.3), (-1, 0), (-0.3, -0.3))]
        pygame.draw.polygon(surf, color, points)
    return surf


def make_background(width, height):
    """나무 판자 배경 플레이스홀더를 만든다 (임시, #12에서 교체).

    Args:
        width: 배경 너비(픽셀). 양의 정수.
        height: 배경 높이(픽셀). 양의 정수.

    Returns:
        (width, height) 크기의 불투명한 SRCALPHA pygame.Surface.

    Raises:
        ValueError: width나 height가 양의 정수가 아닐 때.
    """
    for size in (width, height):
        if not isinstance(size, int) or size <= 0:
            raise ValueError(f"크기는 양의 정수여야 합니다: {size!r}")
    surf = pygame.Surface((width, height), pygame.SRCALPHA)
    plank = max(1, height // 6)
    for i, y in enumerate(range(0, height, plank)):
        color = (150, 100, 60) if i % 2 else (165, 112, 68)
        pygame.draw.rect(surf, color, (0, y, width, plank))
        for k in range(1, 4):
            gy = y + plank * k // 4
            pygame.draw.line(surf, (135, 90, 52), (0, gy), (width, gy))
        pygame.draw.line(surf, (90, 58, 32), (0, y), (width, y), 3)
    return surf
