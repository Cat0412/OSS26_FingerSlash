"""패키지 안의 에셋 이미지를 불러온다.

파일은 assets/images/<category>/<name>.png 에 있다. 최종 아트는 같은
경로의 파일만 바꾸면 되고, 이 코드는 고치지 않아도 된다.
"""

import re
from importlib import resources

import pygame

_NAME = re.compile(r"[a-z0-9_]+")


def load_image(category, name):
    """에셋 이미지를 pygame.Surface로 불러온다.

    Args:
        category: 이미지 종류 폴더 이름 (예: "fruits", "bombs",
            "backgrounds"). 소문자 snake_case.
        name: 확장자를 뺀 파일 이름 (예: "watermelon"). 소문자
            snake_case.

    Returns:
        불러온 pygame.Surface. 화면(display)이 만들어져 있으면
        convert_alpha()를 적용해 그리기 빠른 형식으로 바꾼다.

    Raises:
        FileNotFoundError: category나 name이 snake_case가 아니거나,
            해당 파일이 없을 때.
    """
    if not (_NAME.fullmatch(category) and _NAME.fullmatch(name)):
        raise FileNotFoundError(f"잘못된 에셋 이름: {category!r}/{name!r}")
    path = (resources.files("finger_slash_game") / "assets" / "images"
            / category / f"{name}.png")
    if not path.is_file():
        raise FileNotFoundError(f"에셋 파일이 없습니다: {category}/{name}.png")
    with resources.as_file(path) as file:
        surf = pygame.image.load(str(file))
    if pygame.display.get_surface() is not None:
        surf = surf.convert_alpha()
    return surf
