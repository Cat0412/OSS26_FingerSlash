"""게임 루프 뼈대."""

import pygame

from finger_slash_game.game_rules import GameRules
from finger_slash_game.high_score import load_high_score, save_high_score
from finger_slash_game.hover_button import HoverButton
from finger_slash_game.screen_flow import Screen, ScreenFlow

from finger_slash_game.input_manager import MouseInput, MouseState, PositionInput

WIDTH, HEIGHT = 1280, 720
FPS = 60
BUTTON = (WIDTH // 2 - 110, HEIGHT // 2, 220, 58)


def _read_mouse_state() -> MouseState:
    """왼쪽 버튼 상태와 현재 마우스 픽셀 좌표를 반환한다."""
    return pygame.mouse.get_pressed()[0], pygame.mouse.get_pos()


def _draw_menu(surface, font, flow, progress):
    """시작 또는 재시작 버튼과 현재 최고 점수를 표시한다."""
    label = "START" if flow.screen is Screen.START else "RESTART"
    caption = f"Best: {flow.high_score}"
    if flow.screen is Screen.GAME_OVER:
        caption = f"Score: {flow.game.score}   {caption}"
    header = font.render(caption, True, "white")
    surface.blit(header, header.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 32)))
    pygame.draw.rect(surface, "#244155", BUTTON, border_radius=8)
    pygame.draw.rect(surface, "#2dd4bf", (*BUTTON[:2], int(BUTTON[2] * progress), BUTTON[3]))
    text = font.render(label, True, "white")
    surface.blit(text, text.get_rect(center=pygame.Rect(BUTTON).center))


def run(max_frames=None, *, mouse_input=False, score_path="highscore.json"):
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
        font = pygame.font.Font(None, 36)
        flow = ScreenFlow(GameRules, load_high_score, save_high_score, score_path)
        button = HoverButton(BUTTON)
        frames = 0
        running = True
        mouse: PositionInput | None = MouseInput(_read_mouse_state) if mouse_input else None
        while running and (max_frames is None or frames < max_frames):
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
            screen.fill((0, 0, 0))
            position = mouse.get_position() if mouse is not None else None
            previous = flow.screen
            activated = previous is not Screen.PLAYING and button.update(
                position, pygame.time.get_ticks() / 1000
            )
            flow.update(activated)
            if flow.screen is not previous:
                button = HoverButton(BUTTON)
            if flow.screen is not Screen.PLAYING:
                _draw_menu(screen, font, flow, button.progress)
            if position is not None:
                pygame.draw.circle(screen, (45, 212, 191), position, 6)
            pygame.display.flip()
            clock.tick(FPS)
            frames += 1
        return frames
    finally:
        pygame.quit()
