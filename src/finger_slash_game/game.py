"""게임 루프 뼈대."""

import pygame

from finger_slash_game import placeholder_art

WIDTH, HEIGHT = 800, 600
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
        # 임시: 플레이스홀더 그림 확인용. #7·#12 구현 시 지운다.
        background = placeholder_art.make_background(WIDTH, HEIGHT)
        items = [placeholder_art.make_fruit(kind, 50)
                 for kind in placeholder_art.FRUIT_DRAWERS]
        items.append(placeholder_art.make_bomb(50))
        frames = 0
        running = True
        while running and (max_frames is None or frames < max_frames):
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
            screen.blit(background, (0, 0))
            for i, item in enumerate(items):
                screen.blit(item, (70 + i * 180, HEIGHT // 2 - 50))
            pygame.display.flip()
            clock.tick(FPS)
            frames += 1
        return frames
    finally:
        pygame.quit()
