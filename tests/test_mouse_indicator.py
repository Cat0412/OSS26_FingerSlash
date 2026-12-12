"""실제 Pygame 표면에서 마우스 위치 표시를 확인한다.

game.run을 마우스 입력으로 2프레임 돌리고, 버튼을 떼면 표시가 render.BASE_COLOR 배경으로 바뀌는지 본다.
"""

import pygame

from finger_slash_game.game import run
from finger_slash_game.render import BASE_COLOR


def test_mouse_indicator_disappears_after_release(monkeypatch):
    """첫 프레임에 입력 위치를 그리고 다음 프레임에서 지우는지 확인한다."""
    states = iter([(True, False, False), (False, False, False)])
    position = (100, 200)
    pixels = []
    flip = pygame.display.flip

    def capture_frame():
        """프레임을 표시하기 전에 그려진 픽셀을 기록한다."""
        pixels.append(tuple(pygame.display.get_surface().get_at(position))[:3])
        flip()

    monkeypatch.setattr(pygame.mouse, "get_pressed", states.__next__)
    monkeypatch.setattr(pygame.mouse, "get_pos", lambda: position)
    monkeypatch.setattr(pygame.display, "flip", capture_frame)
    assert run(max_frames=2, mouse_input=True) == 2
    assert pixels == [(45, 212, 191), BASE_COLOR]
