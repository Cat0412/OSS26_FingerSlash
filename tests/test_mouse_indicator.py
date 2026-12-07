"""Check the mouse indicator using real Pygame surfaces."""

import pygame

from finger_slash_game.game import run


def test_mouse_indicator_disappears_after_release(monkeypatch):
    """Draw the active position in the first frame and clear it in the next."""
    states = iter([(True, False, False), (False, False, False)])
    position = (100, 200)
    pixels = []
    flip = pygame.display.flip

    def capture_frame():
        """Record the rendered pixel before presenting the frame."""
        pixels.append(tuple(pygame.display.get_surface().get_at(position))[:3])
        flip()

    monkeypatch.setattr(pygame.mouse, "get_pressed", states.__next__)
    monkeypatch.setattr(pygame.mouse, "get_pos", lambda: position)
    monkeypatch.setattr(pygame.display, "flip", capture_frame)
    assert run(max_frames=2, mouse_input=True) == 2
    assert pixels == [(45, 212, 191), (0, 0, 0)]
