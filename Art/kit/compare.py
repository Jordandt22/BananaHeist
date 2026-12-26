"""Puts the reference views next to the renders, so a model can be checked against its reference at a glance.

    py -3 kit/compare.py RustyPickaxe [paint|baked]
"""
import os
import sys

from PIL import Image, ImageDraw

ART = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIEWS = ("front", "side", "end", "back", "threequarter")   # "end": a machine's far end (-X), where a model has one
HEIGHT = 560


def _fit(path, height=HEIGHT, background=(255, 255, 255)):
    img = Image.open(path).convert("RGBA")
    box = img.getchannel("A").getbbox() if img.getchannel("A").getextrema()[0] < 255 else None
    if box:
        img = img.crop(box)
    flat = Image.new("RGBA", img.size, background + (255,))
    flat.alpha_composite(img)
    w = max(1, round(img.width * height / img.height))
    return flat.convert("RGB").resize((w, height), Image.LANCZOS)


def sheet(name, stage="paint"):
    tiles = []
    for view in VIEWS:
        ref = os.path.join(ART, "ref", f"{name}_{view}.png")
        render = os.path.join(ART, "out", name, "preview", f"{stage}_{view}.png")
        if os.path.exists(ref):
            tiles.append((f"ref {view}", _fit(ref)))
        if os.path.exists(render):
            tiles.append((f"{stage} {view}", _fit(render)))
    dark = os.path.join(ART, "out", name, "preview", f"{stage}_dark.png")
    if os.path.exists(dark):
        tiles.append(("headlamp", Image.open(dark).convert("RGB").resize((HEIGHT * 3 // 4, HEIGHT))))
    pad = 16
    width = sum(t.width for _, t in tiles) + pad * (len(tiles) + 1)
    out = Image.new("RGB", (width, HEIGHT + 50), (236, 236, 236))
    draw = ImageDraw.Draw(out)
    x = pad
    for label, tile in tiles:
        out.paste(tile, (x, 36))
        draw.text((x, 12), label, fill=(30, 30, 30))
        x += tile.width + pad
    path = os.path.join(ART, "out", name, f"compare_{stage}.png")
    out.save(path)
    return path


if __name__ == "__main__":
    print(sheet(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "paint"))
