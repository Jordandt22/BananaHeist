"""The guards' pistol: 1.36 studs long, a dark grey slide on a black frame, with a wide round muzzle.

    py -3 Art/kit/make.py GuardGun [--bake]

Measured from Vault/Reference Images/map/guard_gun.png. The barrel points to -Y; the origin is in the middle of the grip.
The hand holds it at POINTS["Grip"], a little to the gun's right: with a longer gun or without that shift the grip comes
out through the back of the round and the burly guard's hand. One mesh. Two sights, each with a notch: that is what the front, side and back views show.
Numbers below are pixels of the sheet's side view: (across, down), and half widths from the front view; K makes them studs.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from Drill import interp, shrink  # noqa: E402
from Van import Skin, in_sight, patch, rounded, subtract  # noqa: E402

TEX_SIZE = 1024
PREVIEW_RES = (1000, 800)
VIEWS = {"front": (0, -1, 0), "side": (1, 0, 0), "back": (0, 1, 0), "threequarter": (0.52, -0.85, 0.06)}

LENGTH = 1.36                                    # studs, muzzle to the back of the slide
K = LENGTH / (1025 - 328)
GRIP = (856, 430)                                # the origin, in the side view
AXIS = 203                                       # height of the barrel's middle line
SEGS = 32

(SLIDE, FRAME, PANEL, WELL) = range(4)


def Y(px):
    return (px - GRIP[0]) * K


def Z(py):
    return (GRIP[1] - py) * K


POINTS = {"Grip": (-0.0765, 0.0, 0.0), "Muzzle": (0.0, Y(328), Z(AXIS))}

# the slide and what hangs under it, along the gun
TOP = [(381, 113), (400, 111), (440, 108), (500, 106), (1025, 106)]
UNDER = [(381, 291), (500, 291), (540, 284), (919, 284), (936, 272), (976, 260), (1009, 249), (1025, 246)]
WIDE, CORNER, CREASE = 97.5, 35, 241             # half the width, the round of the top edges, where the black frame starts
# half the grip's width, by height
GRIP_WIDE = [(262, 74), (302, 71), (312, 67), (334, 62), (358, 60.5), (382, 62), (430, 65), (478, 68.5), (526, 72), (574, 75.5), (622, 77)]


def build(out_dir):
    import bmesh
    from mathutils import Vector

    import dsart as ds

    parts, mats = [], paints(ds)

    def add(obj):
        parts.append(obj)
        return obj

    def tidy(obj, work):
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        work(bm)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(obj.data)
        bm.free()

    def slab(name, corners, half, r, mat, steps=2, longest=60, turn=3):
        """An outline seen from the side, as thick as 2 * half, its edges rounded by r (less than its corners' own radius)."""
        outline = rounded([(Y(a), Z(b), c * K) for a, b, c in corners], longest=longest * K, steps=turn)
        ends = [(-half, r + 1.2)] + [(-half + r - r * math.sin(k / steps * math.pi / 2), r - r * math.cos(k / steps * math.pi / 2)) for k in range(steps, -1, -1)]
        rings = [[Vector((x * K, a, b)) for a, b in shrink(outline, i * K)] for x, i in ends + [(-a, i) for a, i in ends[::-1]]]
        obj = add(ds.loft(name, rings, [mat] * (len(rings) - 1)))
        tidy(obj, lambda bm: bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.4 * K))
        return obj

    # ------------------------------------------------------------ the slide, with the black frame under its crease
    def section(x, e):
        """Half a slice across the gun, from the middle of the top round to the middle below; e makes it smaller."""
        top, under, w = interp(TOP, x) + e, interp(UNDER, x) - e, WIDE - e
        c = max(CORNER - e, 6)
        half = [(0, top), (0.5 * (w - c), top)]
        half += [(w - c + c * math.sin(t), top + c - c * math.cos(t)) for t in (math.radians(22.5 * k) for k in range(5))]
        half += [(w, 0.5 * (top + c + CREASE)), (w, CREASE)]
        f = max((under - CREASE - 3) / 47, 0.02)
        half += [(w - a, CREASE + 3 + b * f) for a, b in ((1.5, 0), (4, 23), (7, 34), (13.5, 43), (25, 47))]
        half += [(0.35 * w, CREASE + 3 + 47 * f), (0, CREASE + 3 + 47 * f)]
        return half

    ahead = [(381 + 9 * (1 - math.cos(t)), 9 * (1 - math.sin(t))) for t in (math.radians(30 * k) for k in range(4))]
    behind = [(1025 - 13 * (1 - math.cos(t)), 13 * (1 - math.sin(t))) for t in (math.radians(30 * k) for k in range(4))]
    spots = ahead + [(x, 0) for x in (420, 460, 500, 540, 620, 720, 820, 900, 919, 936, 956, 976, 996)] + behind[::-1]
    rings = []
    for x, e in spots:
        half = section(x, e)
        rings.append([Vector((a * K, Y(x), Z(b))) for a, b in half + [(-a, b) for a, b in half[-2:0:-1]]])
    body = add(ds.loft("Slide", rings, [SLIDE] * (len(rings) - 1)))
    for f in body.data.polygons:
        if f.center.z < Z(CREASE) and f.normal.y > -0.9:        # the front stays grey down to its lower edge
            f.material_index = FRAME

    skin = Skin(body)
    ds.set_materials(body, mats)                 # the cut only keeps its own colour if both shapes have the same slots
    for s in (1, -1):
        for k in range(3):
            hole = rounded([(Y(a + 65.3 * k), Z(b), 6 * K) for a, b in ((821.5, 139), (850, 139), (797.5, 220), (768.5, 220))], 1, 2)
            cut = ds.loft("Cut", [[Vector((s * x * K, a, b)) for a, b in hole] for x in (WIDE - 8, WIDE + 20)], [WELL])
            ds.set_materials(cut, mats)
            subtract(body, cut)
    print("[make] slot faces", [f.material_index for f in body.data.polygons].count(WELL))

    # the black plate at the back
    add(patch(ds, "Plate", rounded([(-76 * K, Z(235), 20 * K), (76 * K, Z(235), 20 * K), (76 * K, Z(121), 26 * K), (-76 * K, Z(121), 26 * K)], 60 * K, 3),
              skin.back, [(0, -1.5 * K), (1.2 * K, 1.2 * K), (4 * K, 2 * K)], FRAME, fill=(0.5,)))

    # ------------------------------------------------------------ the muzzle
    muzzle = [(379, 43, WELL), (336, 45, WELL), (331.5, 47, SLIDE), (328.6, 51, SLIDE), (328, 56, SLIDE), (329.6, 63, SLIDE), (333.5, 69.5, SLIDE),
              (339.5, 74.7, SLIDE), (347.5, 77.8, SLIDE), (357, 78.8, SLIDE), (390, 78.8, SLIDE)]
    rings = [[Vector((r * K * math.sin(2 * math.pi * i / SEGS), Y(x), Z(AXIS) + r * K * math.cos(2 * math.pi * i / SEGS))) for i in range(SEGS)] for x, r, _ in muzzle]
    add(ds.loft("Muzzle", rings, [m for _, _, m in muzzle[:-1]]))

    # ------------------------------------------------------------ the two sights, a notch in the middle of each
    for a, b in ((521, 614), (907, 991)):
        outline = rounded([(x * K, Z(z), r * K) for x, z, r in ((-74.5, 118, 1), (74.5, 118, 1), (74.5, 80, 8), (23.5, 80, 7), (23.5, 100, 4), (-23.5, 100, 4), (-23.5, 80, 7), (-74.5, 80, 8))], 80 * K, 2)
        ends = [(a, 5.2), (a, 4), (a + 1.2, 1.2), (a + 4, 0)]
        rings = [[Vector((p, Y(y), q)) for p, q in shrink(outline, i * K)] for y, i in ends + [(a + b - y, i) for y, i in ends[::-1]]]
        sight = add(ds.loft("Sight", rings, [SLIDE] * (len(rings) - 1)))
        tidy(sight, lambda bm: bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.3 * K))

    # ------------------------------------------------------------ the grip, wider at its foot
    grip = slab("Grip", [(708, 262, 1), (712, 292, 15), (738, 335, 40), (747, 375, 40), (781, 455, 60), (840, 622, 22), (998, 622, 19), (909, 325, 40), (911, 289, 17), (956, 262, 1)], 70, 16, FRAME, steps=3)

    def widen(bm):
        for h, _ in GRIP_WIDE[1:-1]:
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, Z(h)), plane_no=(0, 0, 1), dist=1e-6)
        for v in bm.verts:
            v.co.x *= interp(GRIP_WIDE, GRIP[1] - v.co.z / K) / 70
    tidy(grip, widen)

    # the rough parts, cut into all four sides
    ds.set_materials(grip, mats)
    skin = Skin(grip)
    sides = [("Y", Y(777), Y(887), Y(963), Y(856), Z(307), Z(585), skin.side(s)) for s in (1, -1)]
    sides += [("X", -47 * K, 47 * K, 51 * K, -51 * K, Z(334), Z(586), skin.back), ("X", -48.5 * K, 48.5 * K, 51 * K, -51 * K, Z(488), Z(588), skin.front)]
    for _, a, b, c, d, high, low, cast in sides:
        outline = rounded([(a, high, 21 * K), (b, high, 21 * K), (c, low, 21 * K), (d, low, 21 * K)], 30 * K, 3)
        cut = patch(ds, "Cut", outline, cast, [(0, 9 * K), (0, -1.6 * K), (1.6 * K, -3 * K)], PANEL, fill=(0.75, 0.45))
        tidy(cut, lambda bm: bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0))
        for f in cut.data.polygons:
            f.material_index = PANEL
        ds.set_materials(cut, mats)
        subtract(grip, cut)

    # ------------------------------------------------------------ the bow in front of the grip, and the trigger in it
    slab("Bow", [(448, 270, 1), (448, 286, 1), (498, 293, 24), (535, 421, 42), (766, 421, 26), (801, 485, 1), (812, 485, 1), (812, 345, 1), (751, 345, 1), (748, 390, 19),
                 (556, 390, 33), (557, 283, 21), (618, 281, 1), (618, 270, 1)], 43, 10, FRAME, steps=2, turn=5)
    slab("Trigger", [(648, 270, 1), (649, 288, 12), (664, 318, 30), (650, 354, 25), (627, 366, 7), (631, 380, 7), (672, 375, 40), (706, 344, 60), (730, 300, 10), (730, 270, 1)], 20, 5.5, FRAME, longest=16)

    # ------------------------------------------------------------ all together
    count = {}
    for o in parts:
        count[o.name.split(".")[0]] = count.get(o.name.split(".")[0], 0) + ds.tris(o)
        ds.set_materials(o, mats)
        ds.smooth(o, 42)
        ds.mark_piece(o, 0)
    print("[make] triangles:", count)
    gun = ds.join(parts, "GuardGun")
    bm = bmesh.new()
    bm.from_mesh(gun.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], ngon_method="EAR_CLIP")
    bm.to_mesh(gun.data)
    bm.free()

    seen = in_sight(gun)
    ds.unwrap_weighted(gun, lambda f: 0.12 if not seen[f.index] else 0.5 if f.material_index == WELL else 1.35 if f.material_index == PANEL else 1.0, margin=0.003, size=TEX_SIZE)
    return gun


def paints(ds):
    """In slot order. Only a hint of light from above: a guard mostly holds the gun level."""
    def shaded(g, color, rough, dark, reach=0.06, normal=None):
        ao = g.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 16
        ao.inputs["Distance"].default_value = reach
        # a face with no light at all is buried in another shape: it stays bright, or it bleeds dark along the join
        shade = g.ramp(ao.outputs["AO"], [(0.0, "#ffffff"), (0.03, "#ffffff"), (0.10, dark), (0.85, "#ffffff"), (1.0, "#ffffff")])
        return g.finish(g.mix(color, shade, 1.0, "MULTIPLY"), rough, normal)

    def plain(name, down, flat, up, edge, rough, dark):
        g = ds.Graph(name)
        color = g.ramp(g.maprange(g.nz, -1.0, 1.0), [(0.05, down), (0.42, flat), (0.56, flat), (0.95, up)])
        return shaded(g, g.mix(color, edge, g.math("MULTIPLY", g.edge(0.014), 0.55)), rough, dark)

    slide = plain("Slide", "#38393b", "#48494c", "#535458", "#6c6d71", 0.45, "#565658")
    frame = plain("Frame", "#111112", "#151517", "#1b1b1d", "#2d2d30", 0.62, "#5a5a5c")
    well = plain("Well", "#060607", "#08080a", "#0a0a0b", "#0a0a0b", 0.9, "#808080")

    # ---- the rough part of the grip: round bumps in rows, each row shifted by half a bump
    g = ds.Graph("Panel")
    pitch = 9.5 * K
    sideways = g.maprange(g.math("ABSOLUTE", g.nx), 0.5, 0.6)
    u = g.math("DIVIDE", g.mixf(g.x, g.y, sideways), pitch)
    v = g.math("DIVIDE", g.z, pitch * math.sqrt(3))

    def far(shift):
        """distance to the nearest bump of one of the two sets of rows"""
        a = g.math("SUBTRACT", g.math("FRACT", g.math("ADD", u, 100 + shift)), 0.5)
        b = g.math("MULTIPLY", g.math("SUBTRACT", g.math("FRACT", g.math("ADD", v, 100 + shift)), 0.5), math.sqrt(3))
        return g.math("SQRT", g.math("ADD", g.math("MULTIPLY", a, a), g.math("MULTIPLY", b, b)))

    d = g.math("MINIMUM", far(0.0), far(0.5))
    bump = g.maprange(d, 0.52, 0.18)
    tone = g.mix("#29292a", "#414142", g.maprange(g.noise(scale=22, detail=1), 0.35, 0.65))
    color = g.mix("#0a0a0b", tone, g.maprange(d, 0.50, 0.38))
    panel = shaded(g, color, 0.7, "#5a5a5c", normal=g.bump(bump, 0.6, 0.006))
    return [slide, frame, panel, well]
