"""임시 플레이스홀더 그림. 최종 아트(#12)로 교체할 예정이다.

이미지 파일 없이 pygame.draw로만 그린다. 호출하는 쪽은 make_fruit만
쓰면 되므로, 나중에 FRUIT_DRAWERS의 값을 이미지를 불러오는 함수로
바꾸면 호출 코드는 고치지 않아도 된다.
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
