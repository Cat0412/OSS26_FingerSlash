"""게임 루프 뼈대."""

import pygame

from finger_slash_game.input_manager import MouseInput, MouseState, PositionInput

WIDTH, HEIGHT = 1280, 720
FPS = 60


def _read_mouse_state() -> MouseState:
    """왼쪽 버튼 상태와 현재 마우스 픽셀 좌표를 반환한다."""
    return pygame.mouse.get_pressed()[0], pygame.mouse.get_pos()


def run(max_frames=None, *, mouse_input=False):
    """게임 루프를 실행하고 그린 프레임 수를 돌려준다.

    max_frames가 None이면 창을 닫을 때까지 돈다. 정수면 그만큼
    프레임을 그린 뒤 멈춘다 (테스트·CI용).
    mouse_input이 True면 왼쪽 버튼을 누른 위치에 입력 표시를 그린다.
    """
    pygame.init()
    try:
        screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("FingerSlash")
        clock = pygame.time.Clock()
        frames = 0
        running = True
        mouse: PositionInput | None = MouseInput(_read_mouse_state) if mouse_input else None
        while running and (max_frames is None or frames < max_frames):
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
            screen.fill((0, 0, 0))
            if mouse is not None:
                position = mouse.get_position()
                if position is not None:
                    pygame.draw.circle(screen, (45, 212, 191), position, 6)
            pygame.display.flip()
            clock.tick(FPS)
            frames += 1
        return frames
    finally:
        pygame.quit()
