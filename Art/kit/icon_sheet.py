"""The model icons beside the icons the game uses now, for the creator: Art/out/Icons/for_approval.png.

    py -3 Art/kit/icon_sheet.py                                 # the first seven
    py -3 Art/kit/icon_sheet.py BananaBazooka Fedora TopHat     # only these: for_approval_BananaBazooka.png
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ART = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICONS = os.path.join(ART, "out", "Icons")
# label, new icon, its place on hud-icons.png (as in Game/src/client/Ui/Icons.luau) or None
ROWS = (("Banana gun", "BananaGun", (264, 136)), ("Banana peel", "BananaPeel", (392, 136)),
        ("Keycard", "Keycard", (136, 8)), ("Drill", "Drill", (392, 392)), ("Loot bag", "LootBag", (520, 264)),
        ("Guard baton", "GuardBaton", None), ("Guard gun", "GuardGun", None))
LATER = (("Banana bazooka", "BananaBazooka", (264, 520)), ("Fedora", "Fedora", None), ("Top hat", "TopHat", None),
         ("Propeller cap", "PropellerCap", None), ("Sunglasses", "Sunglasses", None),
         ("Boots", "Boots", None), ("Fake moustache", "FakeMoustache", None), ("White sneakers", "Sneakers", None),
         ("Gold chain", "GoldChain", None), ("Bow tie", "BowTie", None))
picked = sys.argv[1:]
if picked:
    ROWS = [row for name in picked for row in ROWS + LATER if row[1] == name]
    assert len(ROWS) == len(picked), "a name is not in ROWS or LATER"
COLUMN, LEFT = 232, 190
PAGE, SLOT, CREAM = "#3a444f", "#11151c", "#FFF0CC"
font = lambda size, bold=False: ImageFont.truetype("segoeuib.ttf" if bold else "segoeui.ttf", size)

current = Image.open(os.path.join(ART, "ui", "hud-icons.png")).convert("RGBA")
page = Image.new("RGBA", (LEFT + COLUMN * len(ROWS) + 10, 1080), PAGE)
draw = ImageDraw.Draw(page)


def tile(x, y, size, picture, inside, colour=SLOT):
    draw.rounded_rectangle((x, y, x + size, y + size), max(6, size // 9), fill=colour)
    if picture:
        small = picture.resize((inside, inside), Image.LANCZOS)
        page.alpha_composite(small, (x + (size - inside) // 2, y + (size - inside) // 2))


for y, text in ((150, "Now"), (390, "New, from\nthe model"), (630, "New, on a\ncream panel"),
                (782, "Phone slot\nnow / new"), (906, "Computer slot\nnow / new"), (984, "Smallest, 18\nphone / comp.")):
    draw.multiline_text((20, y), text, font=font(21, True), fill="white", anchor="lm")
for k, (label, name, spot) in enumerate(ROWS):
    x = LEFT + k * COLUMN
    new = Image.open(os.path.join(ICONS, name + ".png"))
    old = current.crop((*spot, spot[0] + 112, spot[1] + 112)) if spot else None
    draw.text((x + 105, 24), label, font=font(21, True), fill="white", anchor="mm")
    tile(x, 46, 210, old, 168)
    if not old:
        draw.text((x + 105, 151), "no icon yet", font=font(18), fill="#9aa4b0", anchor="mm")
    tile(x, 280, 210, new, 190)
    tile(x, 520, 210, new, 190, CREAM)
    # the toolbar: a 48 slot with a 34 icon, on a phone with two pixels per unit and on a computer with one
    tile(x, 750, 96, old, 68)
    tile(x + 110, 750, 96, new, 68)
    tile(x + 24, 882, 48, old, 34)
    tile(x + 134, 882, 48, new, 34)
    tile(x + 24, 960, 48, new, 36)
    tile(x + 144, 970, 28, new, 18)
draw.text((LEFT, 1035), "Slot rows are at the toolbar's real size (view this picture at 100%).", font=font(17), fill="#c9d1da")
path = os.path.join(ICONS, f"for_approval_{picked[0]}.png" if picked else "for_approval.png")
page.convert("RGB").save(path)
print(path, page.size)
