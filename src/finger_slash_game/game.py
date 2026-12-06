"""게임 루프 뼈대."""

import pygame

WIDTH, HEIGHT = 1280, 720
FPS = 60


def run(max_frames=None):
    """게임 루프를 실행하고 그린 프레임 수를 돌려준다.

    max_frames가 None이면 창을 닫을 때까지 돈다. 정수면 그만큼
    프레임을 그린 뒤 멈춘다 (테스트·CI용).
    """
    pygame.init()
    try:
        screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("FingerSlash")
        clock = pygame.time.Clock()
        frames = 0
        running = True
        while running and (max_frames is None or frames < max_frames):
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
            screen.fill((0, 0, 0))
            pygame.display.flip()
            clock.tick(FPS)
            frames += 1
        return frames
    finally:
        pygame.quit()
