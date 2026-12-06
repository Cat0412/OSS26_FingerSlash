import importlib.util
import os
import re
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame  # noqa: E402
import pytest  # noqa: E402

from finger_slash_game.asset_loader import load_image  # noqa: E402
from finger_slash_game.game import HEIGHT, WIDTH  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "src" / "finger_slash_game" / "assets"
LISTED = re.findall(r"^\| images/(\w+)/(\w+)\.png",
                    (ASSETS / "README.md").read_text(encoding="utf-8"),
                    re.MULTILINE)


def test_readme_lists_every_png():
    on_disk = {p.relative_to(ASSETS / "images").as_posix()
               for p in (ASSETS / "images").rglob("*.png")}
    assert on_disk == {f"{c}/{n}.png" for c, n in LISTED}


@pytest.mark.parametrize("category,name", LISTED)
def test_listed_asset_loads(category, name):
    surf = load_image(category, name)
    if category == "backgrounds":
        assert surf.get_size() == (WIDTH, HEIGHT)
        assert surf.get_at((0, 0)).a == 255
    else:
        assert surf.get_size() == (128, 128)
        assert surf.get_flags() & pygame.SRCALPHA
        assert surf.get_at((0, 0)).a == 0
        assert surf.get_at((64, 64)).a == 255


@pytest.mark.parametrize("category,name", [
    ("fruits", "banana"), ("weapons", "bomb"), ("..", "README"),
    ("fruits", "../bombs/bomb"),
])
def test_load_image_rejects_unknown(category, name):
    with pytest.raises(FileNotFoundError):
        load_image(category, name)


def test_generator_makes_same_file_set(tmp_path):
    spec = importlib.util.spec_from_file_location(
        "generate_placeholders", ROOT / "tools" / "generate_placeholders.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.main(["--out", str(tmp_path)])
    made = {p.relative_to(tmp_path).as_posix() for p in tmp_path.rglob("*.png")}
    assert made == {f"{c}/{n}.png" for c, n in LISTED}
