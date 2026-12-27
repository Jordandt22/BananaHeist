"""Builds the UI image sheets from the approved Figma art in source/.

Run: py -3 build_sheets.py
Writes hud-icons.png and win-panel.png (see-through), paper-grain.png (tiles) and preview.png, and
prints the rectangles for Game/src/client/Ui/Icons.luau. One-colour icons are white so the game can
tint them.
"""

import random
import re
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

HERE = Path(__file__).parent
SOURCE = HERE / "source"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
YELLOW = "#FFD23F"

# name: (file, x, y, width, height, turn yellow into white)
HUD_SIZE = (640, 512)
HUD = {
    "bag": ("hud-bag", 8, 8, 112, 112, True),
    "card": ("version-2/keycard", 136, 8, 112, 112, False),
    "star": ("version-2/star-on", 264, 8, 112, 112, True),
    "bolt": ("version-2/stamina", 392, 8, 112, 112, False),
    "cool": ("version-2/button-cool", 520, 8, 112, 112, False),
    "tick": ("version-2/button-ready", 8, 136, 112, 112, False),
    "arrow": ("arrow", 136, 136, 112, 112, False),
    "gun": ("version-2/banana-gun", 264, 136, 112, 112, False),
    "peel": ("version-2/banana-peel", 392, 136, 112, 112, False),
    "cross": ("version-2/button-cancel", 520, 136, 112, 112, False),
    "aim": ("version-2/button-aim", 8, 264, 112, 112, False),
    "jump": ("version-2/button-jump", 136, 264, 112, 112, False),
    "crouch": ("version-2/button-crouch", 264, 264, 112, 112, False),
    "sprint": ("version-2/button-sprint", 392, 264, 112, 112, False),
    "lootBag": ("version-2/loot-bag", 520, 264, 112, 112, False),
    "heart": ("version-2/health", 8, 392, 112, 112, False),
    "ammo": ("version-2/banana-ammo", 136, 392, 112, 112, False),
    "helpUp": ("version-2/help-up", 264, 392, 112, 112, False),
    "drill": ("version-2/drill", 392, 392, 112, 112, False),
    "drillHeat": ("version-2/drill-heat", 520, 392, 112, 112, False),
}
WIN_SIZE = (1024, 656)  # twice the size in the frame
WIN = {
    "rosette": ("win-rosette", 4, 4, 600, 600, False),
    "seal": ("win-seal", 616, 4, 192, 202, False),
    "bananas": ("win-bananas", 820, 4, 168, 152, False),
    "coin": ("win-coin", 820, 168, 100, 100, False),
    "lootBag": ("win-lootbag", 616, 220, 60, 60, False),
    "starOn": ("win-star-on", 684, 220, 64, 64, False),
    "starOff": ("win-star-off", 756, 220, 64, 64, False),
    "tailLeft": ("win-tail-left", 616, 300, 116, 144, False),
    "tailRight": ("win-tail-right", 744, 300, 116, 144, False),
    "rivet": ("win-rivet", 872, 300, 24, 24, False),
    "guilloche": ("win-guilloche", 4, 616, 780, 36, False),
}
# The arrowhead of the suspicion mark, alone. White, with its dark edge.
ARROW = (
    '<svg width="16" height="20" viewBox="181.5 91 16 22" fill="none" '
    'xmlns="http://www.w3.org/2000/svg"><path d="M184 94L195 102L184 110V94Z" fill="white" '
    'stroke-width="2.5" stroke-linejoin="round" stroke="#10141C"/></svg>'
)


def load(name: str, white: bool) -> str:
    svg = ARROW if name == "arrow" else (SOURCE / f"{name}.svg").read_text(encoding="utf-8")
    if name.startswith("version-2/"):
        if '<g id="' in svg:  # exported with a grey tile: keep only the drawing
            drawing = svg[svg.rindex('<g id="') :]
            drawing = drawing[: drawing.index("</g>") + len("</g>")]
            svg = svg[: svg.index(">") + 1] + drawing + "</svg>"
        name = Path(name).name
    if white:
        svg = svg.replace(YELLOW, "white")
    if name == "win-seal":  # its shine covers the outline, so draw the outline again on top
        outline = re.search(r"<rect[^>]*stroke-width[^>]*/>", svg).group()
        svg = svg.replace("<defs>", outline + "<defs>", 1)
    svg = re.sub(r'id="', f'id="{name}-', svg)  # the files reuse ids
    return svg.replace("url(#", f"url(#{name}-")


def render(pieces: dict, size: tuple[int, int], out: Path) -> None:
    body = ""
    for file, x, y, width, height, white in pieces.values():
        svg = re.sub(
            r'(<svg[^>]*?) width="[\d.]+" height="[\d.]+"',
            rf'\1 width="{width}" height="{height}"',
            load(file, white),
            count=1,
        )
        body += f'<div style="position:absolute;left:{x}px;top:{y}px">{svg}</div>'
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        page = Path(folder) / "sheet.html"
        page.write_text(f'<body style="margin:0">{body}</body>', encoding="utf-8")
        subprocess.run(
            [
                EDGE,
                "--headless=new",
                "--disable-gpu",
                "--hide-scrollbars",
                "--force-device-scale-factor=1",
                "--default-background-color=00000000",
                f"--user-data-dir={folder}/profile",
                f"--window-size={size[0]},{size[1]}",
                f"--screenshot={out}",
                page.as_uri(),
            ],
            check=True,
            capture_output=True,
        )
    image = Image.open(out).convert("RGBA")
    assert image.size == size, image.size
    # Give see-through pixels the colour next to them, so shrinking does not darken the edges.
    alpha = image.getchannel("A")
    solid = image.copy()
    pixels = solid.load()
    for _ in range(3):
        before = solid.copy().load()
        for y in range(size[1]):
            for x in range(size[0]):
                if before[x, y][3] == 0:
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        u, v = x + dx, y + dy
                        if 0 <= u < size[0] and 0 <= v < size[1] and before[u, v][3] > 0:
                            pixels[x, y] = (*before[u, v][:3], 1)
                            break
    solid.putalpha(alpha)
    solid.save(out)


def build_grain(out: Path) -> None:
    """Light brown specks (#8A6A2E at up to 32%), the same on every run. Tiles."""
    dice = random.Random(7)
    image = Image.new("RGBA", (256, 256))
    image.putdata([(138, 106, 46, dice.choice((0, 0, 0, 20, 45, 82))) for _ in range(256 * 256)])
    image.save(out)


def build_preview() -> None:
    page = Image.new("RGBA", (1040, 1206), "#4a5560")
    for path, spot in (("hud-icons.png", (8, 8)), ("win-panel.png", (8, 536))):
        image = Image.open(HERE / path)
        page.alpha_composite(image, spot)
    paper = Image.new("RGBA", (256, 256), "#FFF0CC")
    paper.alpha_composite(Image.open(HERE / "paper-grain.png"))
    page.alpha_composite(paper, (768, 8))
    page.convert("RGB").save(HERE / "preview.png")


render(HUD, HUD_SIZE, HERE / "hud-icons.png")
render(WIN, WIN_SIZE, HERE / "win-panel.png")
build_grain(HERE / "paper-grain.png")
build_preview()
for pieces in (HUD, WIN):
    for name, (_, x, y, width, height, _) in pieces.items():
        print(f"{name} = {x}, {y}, {width}, {height}")
