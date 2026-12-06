"""임시 플레이스홀더 PNG를 placeholder_art.py 그림으로 다시 만든다.

사용법: python tools/generate_placeholders.py [--out 폴더] [--force]
기본 출력 폴더는 src/finger_slash_game/assets/images 이다.
이미 있는 파일(최종 아트일 수 있음)은 --force 없이는 덮어쓰지 않는다.
"""

import argparse
import os
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame  # noqa: E402

from finger_slash_game import placeholder_art  # noqa: E402
from finger_slash_game.game import HEIGHT, WIDTH  # noqa: E402

DEFAULT_OUT = (Path(__file__).resolve().parents[1]
               / "src" / "finger_slash_game" / "assets" / "images")
SPRITE_RADIUS = 64  # 과일·폭탄 PNG는 128×128


def placeholder_images():
    """(images 아래 상대 경로, Surface) 목록을 돌려준다."""
    images = [(f"fruits/{kind}.png",
               placeholder_art.make_fruit(kind, SPRITE_RADIUS))
              for kind in placeholder_art.FRUIT_DRAWERS]
    images.append(("bombs/bomb.png", placeholder_art.make_bomb(SPRITE_RADIUS)))
    images.append(("backgrounds/board.png",
                   placeholder_art.make_background(WIDTH, HEIGHT)))
    return images


def main(argv=None):
    parser = argparse.ArgumentParser(description="플레이스홀더 PNG 생성")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--force", action="store_true",
                        help="이미 있는 파일도 덮어쓴다")
    args = parser.parse_args(argv)
    for rel, surf in placeholder_images():
        path = args.out / rel
        if path.exists() and not args.force:
            print(f"건너뜀 (이미 있음): {path}")
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        pygame.image.save(surf, str(path))
        print(f"저장: {path}")


if __name__ == "__main__":
    main()
