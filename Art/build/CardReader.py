"""The wall card reader (1.14 studs wide, 1.70 high, 0.64 deep with its lens) and the manager's gold keycard (1.0 long).

    py -3 Art/kit/make.py CardReader [--bake]

Measured from Vault/Reference Images/map/keycard.png. The reader's front faces -Y; the origin is in the middle of its flat
back, on the wall. Meshes on one set of maps: CardReader, Lens (in the game it loses its maps, so the code can turn it red
or green) and Keycard, which stands beside the reader here: chip to -Y, magnetic stripe to +Y.
Numbers below are pixels of the sheet's front view, with K making them studs.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from Van import in_sight, pillow, subtract  # noqa: E402

TEX_SIZE = 1024
PREVIEW_RES = (1200, 780)
VIEWS = {"front": (0, -1, 0), "side": (1, 0, 0), "back": (0, 1, 0), "threequarter": (0.55, -1, 0)}

K = 1 / 249                                      # the card is exactly one stud long
MID = (172.5, 387)                               # the middle of the reader
HALF, DEEP = (142, 211.5), 107                   # half its size, and how far its front stands off the wall
LENS_Z, SLOT_Z = 387 - 306, 387 - 466
CARD, CARD_HALF = (350, 60, 387 - 518.5), (13, 124.5, 73)      # middle of the card, and half its thickness, length, height

(BLUE, GREEN, GOLD, WELL, LENS, CARD_GOLD, CHIP, PLATE) = range(8)

POINTS = {"Lens": (0.0, -DEEP * K, LENS_Z * K), "Slot": (0.0, -DEEP * K, SLOT_Z * K)}


def soft_box(half, r, corner=7):
    """A rectangle round (0, 0) with round corners; always the same number of points."""
    a, b = half[0] - r, half[1] - r
    return [(sx * a + r * math.cos(t), sy * b + r * math.sin(t))
            for sx, sy, start in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270))
            for t in (math.radians(start + 90 * k / corner) for k in range(corner + 1))]


def build(out_dir):
    import bmesh
    import bpy
    from mathutils import Vector

    import dsart as ds

    parts, mats = [], paints(ds)

    def add(obj, piece=0):
        ds.set_materials(obj, mats)
        ds.mark_piece(obj, piece)
        parts.append(obj)
        return obj

    def box_loft(name, z, half, r, profile, corner=7, **ends):
        """profile = (how far in from the edge, how far off the wall, material of the stretch that starts there)"""
        rings = [[Vector((x * K, -off * K, (z + h) * K)) for x, h in soft_box((half[0] - d, half[1] - d), max(r - d, 4), corner)]
                 for d, off, _ in profile]
        return ds.loft(name, rings, [m for _, _, m in profile[:-1]], **ends)

    def round_loft(name, z, profile, segs=32, **ends):
        """the same for a round part; the first number is the radius"""
        rings = [[Vector((r * K * math.sin(2 * math.pi * i / segs), -off * K, (z + r * math.cos(2 * math.pi * i / segs)) * K)) for i in range(segs)]
                 for r, off, _ in profile]
        return ds.loft(name, rings, [m for _, _, m in profile[:-1]], **ends)

    # ------------------------------------------------------------ the reader
    def turn(r, start, end, steps=4):
        """a quarter round between two (in, off) points: first across, then along"""
        return [(start[0] + (end[0] - start[0]) * (1 - math.cos(t)), start[1] + (end[1] - start[1]) * math.sin(t), r)
                for t in (math.radians(90 * k / steps) for k in range(steps + 1))]

    back = [(33, 3, PLATE), (30, 3, BLUE), (27, 0.5, BLUE), (24, 0, BLUE)] + [(i, o, BLUE) for i, o, _ in turn(0, (0, 20), (20, 0))[::-1]]
    front = turn(BLUE, (0, DEEP - 19), (17, DEEP)) + [(21, DEEP - 0.5, BLUE), (25, DEEP - 3, BLUE), (27.5, DEEP - 9, BLUE)]
    panel = [(28, DEEP - 11, GREEN), (28.5, DEEP - 8, GREEN), (30.5, DEEP - 5.5, GREEN), (34, DEEP - 4.5, GREEN), (60, DEEP - 4.5, GREEN)]
    housing = box_loft("Housing", 0, HALF, 61, back + front + panel)
    ds.set_materials(housing, mats)              # the cut only keeps its own colour if both shapes have the same slots
    cut = box_loft("Cut", SLOT_Z, (92, 28), 14, [(0, DEEP - 64, WELL), (0, DEEP + 30, WELL)], corner=2)
    ds.set_materials(cut, mats)
    subtract(housing, cut)
    add(housing)

    add(round_loft("Ring", LENS_Z, [(82, DEEP - 9, GOLD), (82, DEEP + 6, GOLD), (80, DEEP + 12.5, GOLD), (76, DEEP + 17, GOLD), (70.5, DEEP + 19, GOLD),
                                    (65, DEEP + 17.5, GOLD), (61, DEEP + 13.5, GOLD), (59.5, DEEP + 8, GOLD), (59.5, DEEP - 9, GOLD)], start=None, end=None))
    # the rim of the slot carries its dark inside
    add(box_loft("Rim", SLOT_Z, (105.5, 42), 30, [(0, DEEP - 9, GOLD), (0, DEEP + 13, GOLD), (2, DEEP + 20, GOLD), (6, DEEP + 25.5, GOLD), (11, DEEP + 27.5, GOLD),
                                                  (15.5, DEEP + 26, GOLD), (19, DEEP + 21, GOLD), (20.5, DEEP + 14, GOLD), (20.5, DEEP + 6, WELL), (20.5, DEEP - 56, WELL)],
                 corner=5, start=None))
    dome = [(58 * math.cos(t), DEEP - 4 + 55 * math.sin(t), LENS) for t in (math.radians(a) for a in (0, 14, 28, 42, 55, 67, 78))]
    add(round_loft("Lens", LENS_Z, [(57, DEEP - 8, LENS)] + dome, segs=28, end=(0, -(DEEP + 51) * K, LENS_Z * K)), 1)

    # ------------------------------------------------------------ the card, beside it
    middle = Vector(CARD) * K
    out, across, up = (0, -1, 0), (1, 0, 0), (0, 0, 1)

    def flat(name, x, z, side, half, r, turn, mat, **more):
        """A soft pad on the card's front (side 1) or back (-1); half = (half its thickness, half its size)."""
        spot = middle + Vector((x, -side * CARD_HALF[0], z)) * K
        return add(pillow(ds, name, spot, [h * K for h in half], r * K, mat, axes=(out, across, up), turn=turn * K, **more), 2)

    card = add(pillow(ds, "Card", middle, [h * K for h in CARD_HALF], 11 * K, CARD_GOLD, axes=(out, across, up), turn=31 * K, steps=3, corner=6), 2)
    for name, x0, x1, y0, y1 in (("Chip", 390.5, 439, 479, 556), ("ChipA", 353, 391.5, 479, 502.5), ("ChipB", 353, 391.5, 505, 529.5), ("ChipC", 353, 391.5, 532, 556)):
        flat(name, (x0 + x1) / 2 - 456.5, 518.5 - (y0 + y1) / 2, 1, (3.5, (x1 - x0) / 2, (y1 - y0) / 2), 2.5, 8, CHIP, steps=2, corner=3)

    # ------------------------------------------------------------ all together
    count = {}
    for o in parts:
        count[o.name] = ds.tris(o)
        ds.smooth(o, 50)
    print("[make] triangles:", count)
    reader = ds.join(parts, "CardReader")
    reader["pieces"] = "Lens,Keycard"
    bm = bmesh.new()
    bm.from_mesh(reader.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], ngon_method="EAR_CLIP")
    bm.to_mesh(reader.data)
    bm.free()

    seen = in_sight(reader)
    piece = [d.value for d in reader.data.attributes["piece"].data]

    def detail(face):
        if not seen[face.index] or face.material_index in (LENS, WELL):
            return 0.12                          # the lens has no texture in the game
        if piece[face.index] == 0 and face.normal.y > 0.7:
            return 0.25                          # against the wall
        return 1.0

    ds.unwrap_weighted(reader, detail, margin=0.003, size=TEX_SIZE)
    return reader


def paints(ds):
    """In slot order, with light from above painted in. The lens is one plain colour, as in the game."""
    def shaded(g, color, rough, dark, reach=0.1):
        ao = g.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 16
        ao.inputs["Distance"].default_value = reach
        # a face with no light at all is buried in another shape: it stays bright, or it bleeds dark along the join
        shade = g.ramp(ao.outputs["AO"], [(0.0, "#ffffff"), (0.03, "#ffffff"), (0.10, dark), (0.85, "#ffffff"), (1.0, "#ffffff")])
        return g.finish(g.mix(color, shade, 1.0, "MULTIPLY"), rough)

    def tones(g, colors, edge, strength):
        """colors: facing down, sideways, up, straight up"""
        down, flat, up, top = colors
        color = g.ramp(g.maprange(g.nz, -1.0, 1.0), [(0.05, down), (0.42, flat), (0.56, flat), (0.80, up), (1.0, top)])
        return g.mix(color, edge, g.math("MULTIPLY", g.edge(0.02), strength)) if edge else color

    def plain(name, colors, rough, dark, edge=None, strength=0.5, reach=0.1):
        g = ds.Graph(name)
        return shaded(g, tones(g, colors, edge, strength), rough, dark, reach)

    lens = ds.Graph("Lens")
    # the card, with the magnetic stripe painted on its back
    card = ds.Graph("CardGold")
    x, z = (card.math("SUBTRACT", v, m * K) for v, m in ((card.x, CARD[0]), (card.z, CARD[2])))
    inside = card.maprange(card.ny, 0.55, 0.65)
    for far in (card.math("SUBTRACT", card.math("ABSOLUTE", x), 118 * K), card.math("SUBTRACT", card.math("ABSOLUTE", card.math("SUBTRACT", z, 38 * K)), 14.5 * K)):
        inside = card.math("MULTIPLY", inside, card.maprange(far, 0.002, -0.002))
    stripe = card.mix(tones(card, ("#d48500", "#fdb002", "#ffcd1c", "#ffd93c"), "#ffd034", 0.4), "#242526", inside)
    return [plain("Blue", ("#566c82", "#7089a2", "#86a0bb", "#90aac5"), 0.5, "#5f6a78", edge="#8da5c1", strength=0.35),
            plain("Green", ("#07401f", "#0c5532", "#1c6d42", "#2f7d57"), 0.5, "#4a6a58"),
            plain("Gold", ("#c27400", "#f9a600", "#ffd21c", "#ffe35a"), 0.32, "#8a5a20", edge="#ffd94a", strength=0.45),
            plain("Well", ("#040303", "#050404", "#060505", "#060505"), 0.9, "#808080"),
            lens.finish("#f0140f", 0.22),
            shaded(card, stripe, 0.4, "#b07a28"),
            plain("Chip", ("#d99a1c", "#fecf49", "#ffee5c", "#fff37c"), 0.35, "#a4701c", edge="#fff07a", strength=0.5, reach=0.03),
            plain("Plate", ("#45586a", "#546a7e", "#60788e", "#667e94"), 0.6, "#5f6a78")]
