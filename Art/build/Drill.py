"""The cordless vault drill: 2.05 studs long, 1.57 high, 0.51 wide, with a bit that can spin.

    py -3 Art/kit/make.py Drill [--bake]

Measured from Vault/Reference Images/map/drill.png. The bit points to -Y; the origin is in the middle of the grip, where
the hand holds it. Meshes: Drill, and Bit on the same maps (it turns about its own long axis, see POINTS).
Numbers below are pixels of the sheet's side view: (across, down), with K making them studs.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from Van import Skin, in_sight, inset, patch, pillow, rounded, subtract  # noqa: E402

TEX_SIZE = 1024
PREVIEW_RES = (1000, 780)
VIEWS = {"front": (0, -1, 0), "side": (1, 0, 0), "back": (0, 1, 0), "threequarter": (1, -0.62, 0.10)}

K = 1 / 400
GRIP = (900, 440)                                # the origin, in the side view
AXIS = 165                                       # height of the motor's middle line
SEGS = 28

(ORANGE, BLACK, RED, SILVER, STEEL, WELL) = range(6)


def Y(px):
    return (px - GRIP[0]) * K


def Z(py):
    return (GRIP[1] - py) * K


POINTS = {"Grip": (0.0, 0.0, 0.0), "BitBase": (0.0, Y(600), Z(AXIS)), "BitTip": (0.0, Y(319), Z(AXIS))}


def interp(table, t):
    import numpy as np
    return float(np.interp(t, [a for a, _ in table], [b for _, b in table]))


def shrink(outline, d):
    """inset() that never crosses itself: where a tight corner folds over, its points all move to where the two straight
    offset edges meet. Same number of points; the doubled ones are merged afterwards."""
    def off(p):
        """distance to the outline"""
        best = 1e9
        for a, b in zip(outline, outline[1:] + outline[:1]):
            u, v = (b[0] - a[0], b[1] - a[1]), (p[0] - a[0], p[1] - a[1])
            t = max(0.0, min(1.0, (u[0] * v[0] + u[1] * v[1]) / ((u[0] ** 2 + u[1] ** 2) or 1e-12)))
            best = min(best, math.hypot(v[0] - u[0] * t, v[1] - u[1] * t))
        return best

    pts, n = inset(outline, d), len(outline)
    bad = [off(p) < d * 0.97 for p in pts]
    if d <= 0 or not any(bad):
        return pts
    first = next(i for i in range(n) if bad[i] and not bad[i - 1])
    i = 0
    while i < n:
        if not bad[(first + i) % n]:
            i += 1
            continue
        k = i
        while bad[(first + k) % n]:
            k += 1
        a1, b0 = pts[(first + i - 1) % n], pts[(first + k) % n]
        o0, o1, o2, o3 = (outline[(first + j) % n] for j in (i - 1, i, k - 1, k))      # the edges beside the fold
        u, v, w = (o1[0] - o0[0], o1[1] - o0[1]), (o3[0] - o2[0], o3[1] - o2[1]), (b0[0] - a1[0], b0[1] - a1[1])
        cross = u[0] * v[1] - u[1] * v[0]
        t = (w[0] * v[1] - w[1] * v[0]) / cross if abs(cross) > 1e-12 else 0.0
        meet = (a1[0] + u[0] * t, a1[1] + u[1] * t)
        if math.dist(meet, a1) > 1.5 * math.hypot(*w) + 1e-9:
            meet = ((a1[0] + b0[0]) / 2, (a1[1] + b0[1]) / 2)
        for j in range(i, k):
            pts[(first + j) % n] = meet
        i = k
    return pts


# the handle, by height: back edge, front edge, half the width
BACK = [(205, 1056), (232, 1052), (247, 1046), (262, 1040), (278, 1026), (286, 1006), (294, 989), (307, 977), (322, 970), (340, 968), (524, 968)]
FRONT = [(205, 866), (350, 866), (364, 836), (372, 833), (397, 833), (524, 839)]
WIDE = [(205, 70), (232, 67), (245, 64), (260, 60), (270, 56), (282, 53), (300, 51), (320, 50), (524, 50)]
RUBBER = (398, 516, 909)                         # the black grip: top, bottom, and how far back it reaches


def build(out_dir):
    import bmesh
    import bpy
    from mathutils import Vector

    import dsart as ds

    parts, mats = [], paints(ds)

    def add(obj):
        parts.append(obj)
        return obj

    def turned(name, profile, segs=SEGS, start="flat", end="flat"):
        """A round part on the motor's line: profile = (across, radius, material of the stretch that starts there)."""
        rings = [[Vector((r * K * math.sin(2 * math.pi * i / segs), Y(x), Z(AXIS) + r * K * math.cos(2 * math.pi * i / segs)))
                  for i in range(segs)] for x, r, _ in profile]
        return add(ds.loft(name, rings, [m for _, _, m in profile[:-1]], start, end))

    def slab(name, corners, half, r, mat, steps=2):
        """An outline seen from the side, as thick as 2 * half, its edges rounded by r (less than its corners' own radius)."""
        outline = rounded([(Y(a), Z(b), c * K) for a, b, c in corners], longest=70 * K, steps=3)
        rings = []
        ends = [(-half, r + 1.2)] + [(-half + r - r * math.sin(k / steps * math.pi / 2), r - r * math.cos(k / steps * math.pi / 2)) for k in range(steps, -1, -1)]
        for x, i in ends + [(-a, i) for a, i in ends[::-1]]:
            rings.append([Vector((x * K, a, b)) for a, b in shrink(outline, i * K)])
        obj = add(ds.loft(name, rings, [mat] * (len(rings) - 1)))
        tidy(obj, lambda bm: bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.4 * K))
        return obj

    def tidy(obj, work):
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        work(bm)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(obj.data)
        bm.free()

    # ------------------------------------------------------------ the motor, front to back
    turned("Nose", [(601, 40, BLACK), (601, 43.5, BLACK), (592, 45, BLACK), (590, 49, BLACK), (596, 58, BLACK), (611, 68.5, BLACK),
                    (636, 77, BLACK), (658, 81.5, BLACK), (664, 81.5, BLACK)])
    turned("Collet", [(602, 26, SILVER), (595, 27, SILVER), (593, 30, SILVER), (593, 40, SILVER), (596, 43.8, SILVER), (602, 43.8, SILVER)],
           start=None, end=None)
    sleeve = turned("Sleeve", [(660, 78, ORANGE), (652, 82, ORANGE), (651, 85.5, ORANGE), (655, 89, ORANGE), (672, 92.5, ORANGE),
                               (700, 94, ORANGE), (760, 96, ORANGE)])
    turned("Collar", [(756, 92, BLACK), (753, 97, BLACK), (756, 100, BLACK), (763, 102, BLACK), (858, 102, BLACK), (865, 100, BLACK),
                      (868, 97, BLACK), (866, 90, BLACK)])
    body = turned("Body", [(850, 92, ORANGE), (1032, 93, ORANGE), (1072, 94.5, ORANGE), (1082, 94.5, ORANGE)])

    # ribs round the sleeve
    skin = Skin(sleeve)
    for i in range(12):
        t = math.radians(30 * i + 9)
        out, side = Vector((math.cos(t), 0, math.sin(t))), Vector((-math.sin(t), 0, math.cos(t)))
        mid = Vector((0, 0, Z(AXIS)))
        cast = lambda a, b: skin.ray(mid + out * 3 + side * b + Vector((0, a, 0)), -out)
        add(patch(ds, "Rib", rounded([(Y(683), -10 * K, 9 * K), (Y(751), -10 * K, 9 * K), (Y(751), 10 * K, 9 * K), (Y(683), 10 * K, 9 * K)], 1, 2),
                  cast, [(0, -1.5 * K), (3.2 * K, 3.6 * K)], ORANGE, fill=(0.35,), dome=0.4 * K))

    skin = Skin(body)
    # the pad on top
    add(patch(ds, "Pad", rounded([(Y(884), -38 * K, 26 * K), (Y(1021), -38 * K, 26 * K), (Y(1021), 38 * K, 26 * K), (Y(884), 38 * K, 26 * K)], 40 * K, 3),
              lambda a, b: skin.ray((b, a, 20), (0, 0, -1)), [(0, -2 * K), (3 * K, 2.5 * K), (13 * K, 8.5 * K), (18 * K, 9.5 * K)], ORANGE, fill=(0.5,)))
    # the badge on both sides: a raised rim round a flat middle
    for s in (1, -1):
        add(patch(ds, "Badge", rounded([(Y(897), Z(212), 14 * K), (Y(1026), Z(212), 14 * K), (Y(1026), Z(112), 14 * K), (Y(897), Z(112), 14 * K)], 26 * K, 2),
                  skin.side(s), [(0, -2 * K), (2 * K, 4 * K), (5 * K, 5 * K), (8 * K, 1 * K)], ORANGE, fill=(0.6,)))
    # the vents: a dark hole with bars in it
    ds.set_materials(body, mats)                 # the cut only keeps its own colour if both shapes have the same slots
    for s in (1, -1):
        hole = rounded([(Y(1037), Z(210), 7 * K), (Y(1071), Z(210), 7 * K), (Y(1073), Z(120), 7 * K), (Y(1037), Z(120), 7 * K)], 1, 2)
        cut = ds.loft("Cut", [[Vector((s * x * K, a, b)) for a, b in hole] for x in (58, 120)], [WELL])
        ds.set_materials(cut, mats)
        subtract(body, cut)
        print("[make] vent faces", [f.material_index for f in body.data.polygons].count(WELL))
        for z in (146, 181):
            add(ds.loft("Bar", [ds.ellipse_ring((s * 80 * K, Y(x), Z(z)), (1, 0, 0), (0, 0, 1), 7 * K, 7 * K, 8) for x in (1033, 1077)], [BLACK], None, None))
        add(ds.loft("Bar", [ds.ellipse_ring((s * 71 * K, Y(1055), Z(z)), (1, 0, 0), (0, 1, 0), 5 * K, 5 * K, 6) for z in (114, 216)], [BLACK], None, None))

    # the back: black ring, orange lugs with gaps, round cap
    turned("Ring", [(1078, 88, BLACK), (1079, 95, BLACK), (1082, 97, BLACK), (1092, 97, BLACK), (1095, 95.5, BLACK), (1096, 70, BLACK)])
    gaps = [27, 63, 117, 153, 207, 243, 297, 333]
    for a, b in zip(gaps, gaps[1:] + [387]):
        rings = []
        n = 3 if b - a < 45 else 4
        for k in range(n + 1):
            t = math.radians(a + 7.5 + (b - a - 15) * k / n)
            way = Vector((math.sin(t), 0, math.cos(t)))
            rings.append([Vector((0, Y(x), Z(AXIS))) + way * r * K for x, r in ((1093, 86.5), (1108, 86.5), (1109, 88.5), (1105, 94), (1093, 97.5))])
        add(ds.loft("Lug", rings, [ORANGE] * n))
    turned("Cap", [(1094, 79, ORANGE), (1112, 79, ORANGE), (1122, 75.5, ORANGE), (1130.5, 66, ORANGE), (1135.5, 50, ORANGE), (1137, 27, ORANGE)],
           end=(0, Y(1137.3), Z(AXIS)))

    # ------------------------------------------------------------ the handle
    top, bottom, seam = RUBBER
    rows = [(205, 0), (232, 0), (247, 0), (262, 0), (270, 0), (278, 0), (286, 0), (294, 0), (300, 0), (307, 0), (322, 0), (350, 0), (364, 0), (372, 0), (top - 1, 0), (top + 1.5, 2), (455, 2), (bottom, 2), (524, 2)]
    rings = []
    for h, d in rows:
        yf, yb, w = interp(FRONT, h) + d, interp(BACK, h), interp(WIDE, h)
        rf, rb, near = 17, 34, min(w, 51)
        side = near - (6 if d else 0)                # the black grip is a little narrower than the orange behind it
        half = [(0, yf), (0.55 * (side - rf), yf)]
        half += [(side - rf + rf * math.sin(t), yf + rf - rf * math.cos(t)) for t in (math.radians(30 * k) for k in range(4))]
        half += [(side, seam - 1.5), (near, seam + 0.5), (near, 930)]
        half += [(w - rb + rb * math.cos(t), yb - rb + rb * math.sin(t)) for t in (math.radians(30 * k) for k in range(4))]
        half += [(0.5 * (w - rb), yb), (0, yb)]
        ring = half + [(-x, y) for x, y in half[-2:0:-1]]
        rings.append([Vector((x * K, Y(y), Z(h))) for x, y in ring])
    handle = add(ds.loft("Handle", rings, [ORANGE] * (len(rings) - 1)))
    n, front = len(rings[0]), 7                  # the first 7 faces of each half lie in front of the seam
    for f in handle.data.polygons[:n * (len(rings) - 1)]:
        i, j = divmod(f.index, n)
        if rows[i + 1][1] and (j < front or j >= n - front):
            f.material_index = BLACK

    slab("Housing", [(783, 236, 8), (783, 271, 8), (856, 272, 6), (862, 296, 8), (862, 344, 12), (848, 357.5, 8), (830.5, 357.5, 6), (831, 372, 7), (860, 372, 12),
                     (877, 352, 6), (905, 351.5, 10), (914, 330, 8), (921, 288, 20), (948, 236, 8)], 52.5, 3, BLACK)
    slab("Trigger", [(783, 273.5, 18), (800, 314, 20), (790, 360, 22), (870, 360, 16), (870, 273.5, 16)], 39, 8, RED, steps=3)

    # ------------------------------------------------------------ the battery
    slab("Shoe", [(786, 513.5, 17), (1013, 513.5, 19), (1014, 579, 17), (838, 579, 17)], 84.5, 12, ORANGE, steps=3)
    slab("Battery", [(693, 588, 14), (747, 512, 16), (789, 512, 16), (825, 561, 16), (1030, 561, 20), (1030, 690, 18), (693, 690, 16)], 84, 13, BLACK, steps=3)
    for s in (1, -1):
        add(pillow(ds, "Plate", (s * 85 * K, Y(899.5), Z(625.5)), (16 * K, 115.5 * K, 45.5 * K), 9 * K, ORANGE, turn=24 * K, steps=2, corner=4))
    along = Vector((0, 54, 76)).normalized()
    out = Vector((0, -along.z, along.y))
    add(pillow(ds, "Button", Vector((0, Y(720), Z(550))) + out * 2.0 * K, (6 * K, 38 * K, 33 * K), 3.5 * K, SILVER, axes=(out, (1, 0, 0), along), turn=9 * K, steps=2, corner=3))

    # ------------------------------------------------------------ the bit: two grooves, each with one sharp edge
    lobe = [(0.0, 15.0), (0.09, 16.6), (0.20, 18.4), (0.34, 20.0), (0.52, 21.0), (0.72, 21.3), (0.88, 21.0), (0.965, 19.6)]
    spots = [320, 322, 326, 332, 340] + [340 + 262 * k / 38 for k in range(1, 39)]
    rings = []
    for x in spots:
        end = math.sqrt(max(0.0, 1 - ((342 - x) / 23) ** 2)) if x < 342 else 1.0
        ring = []
        for u, r in lobe + [(1 + u, r) for u, r in lobe]:
            t = math.pi * u + 2 * math.pi * x / 127
            ring.append(Vector((r * end * K * math.sin(t), Y(x), Z(AXIS) + r * end * K * math.cos(t))))
        rings.append(ring)
    bit = ds.loft("Bit", rings, [STEEL] * (len(rings) - 1), start=(0, Y(319), Z(AXIS)))
    # the twisted faces must be split along their short side, or the bit looks scaly
    tidy(bit, lambda bm: bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) == 4], quad_method="SHORT_EDGE"))

    # ------------------------------------------------------------ all together
    count = {}
    for o in parts + [bit]:
        count[o.name.split(".")[0]] = count.get(o.name.split(".")[0], 0) + ds.tris(o)
        ds.set_materials(o, mats)
        ds.smooth(o, 80 if o is bit else 50)
        ds.mark_piece(o, 1 if o is bit else 0)
    print("[make] triangles:", count)
    drill = ds.join(parts + [bit], "Drill")
    drill["pieces"] = "Bit"
    bm = bmesh.new()
    bm.from_mesh(drill.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], ngon_method="EAR_CLIP")
    bm.to_mesh(drill.data)
    bm.free()

    seen = in_sight(drill)

    def detail(face):
        if not seen[face.index]:
            return 0.12
        return 0.5 if face.material_index == WELL else 1.0

    ds.unwrap_weighted(drill, detail, margin=0.003, size=TEX_SIZE)
    return drill


def paints(ds):
    """In slot order. Light from above is painted in, except on the bit, which spins."""
    def shaded(g, color, rough, dark, reach=0.12, own=False, line=None):
        if line:                                 # a short, darker shadow right beside small edges
            near = g.nodes.new("ShaderNodeAmbientOcclusion")
            near.samples = 16
            near.inputs["Distance"].default_value = 0.022
            color = g.mix(color, g.ramp(near.outputs["AO"], [(0.0, "#ffffff"), (0.03, "#ffffff"), (0.12, line), (0.92, "#ffffff"), (1.0, "#ffffff")]), 1.0, "MULTIPLY")
        ao = g.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 16
        ao.only_local = own
        ao.inputs["Distance"].default_value = reach
        # a face with no light at all is buried in another shape: it stays bright, or it bleeds dark along the join
        shade = g.ramp(ao.outputs["AO"], [(0.0, "#ffffff"), (0.03, "#ffffff"), (0.10, dark), (0.80, "#ffffff"), (1.0, "#ffffff")])
        return g.finish(g.mix(color, shade, 1.0, "MULTIPLY"), rough)

    def tones(g, down, flat, up, top):
        return g.ramp(g.maprange(g.nz, -1.0, 1.0), [(0.05, down), (0.42, flat), (0.56, flat), (0.80, up), (1.0, top)])

    both = lambda g, *m: m[0] if len(m) == 1 else g.math("MULTIPLY", m[0], both(g, *m[1:]))
    soft = 0.002

    # ---- orange plastic, with the three yellow stripes in the badge
    g = ds.Graph("Orange")
    color = tones(g, "#c94a00", "#fb7002", "#ff8416", "#ff8f26")
    lean = g.math("SUBTRACT", g.y, g.math("MULTIPLY", g.math("SUBTRACT", g.z, Z(183)), 0.49))
    row = both(g, g.maprange(g.z, Z(183) - soft, Z(183) + soft), g.maprange(g.z, Z(142) + soft, Z(142) - soft), g.maprange(g.math("ABSOLUTE", g.nx), 0.5, 0.6))
    stripes = None
    for k in range(3):
        a, b = Y(914 + 29.3 * k), Y(933.5 + 29.3 * k)
        one = both(g, g.maprange(lean, a - soft, a + soft), g.maprange(lean, b + soft, b - soft))
        stripes = one if stripes is None else g.math("MAXIMUM", stripes, one)
    color = g.mix(color, "#ffe100", g.math("MULTIPLY", stripes, row))
    orange = shaded(g, color, 0.42, "#a8502a", line="#8a3c14")

    def plain(name, colors, rough, dark, edge=None, reach=0.12):
        g = ds.Graph(name)
        color = tones(g, *colors)
        if edge:
            color = g.mix(color, edge, g.math("MULTIPLY", g.edge(0.02), 0.5))
        return shaded(g, color, rough, dark, reach)

    black = plain("Black", ("#191615", "#292422", "#38322f", "#403936"), 0.6, "#5c5452", edge="#4c4643")
    red = plain("Red", ("#b00a20", "#f0132c", "#ff3048", "#ff3c52"), 0.4, "#a04050")
    silver = plain("Silver", ("#a9a9ae", "#d2d1d4", "#e6e6e9", "#efeff1"), 0.35, "#8a8a92")

    # ---- the steel bit: bright on its ridges, darker down in the grooves
    g = ds.Graph("Steel")
    far = g.math("SQRT", g.math("ADD", g.math("POWER", g.x, 2.0), g.math("POWER", g.math("SUBTRACT", g.z, Z(AXIS)), 2.0)))
    tip = g.maprange(g.y, Y(345), Y(330))
    color = g.ramp(g.maprange(far, 14.5 * K, 21 * K), [(0.0, "#6c6c72"), (0.35, "#a0a0a6"), (0.80, "#cdcdd2"), (1.0, "#dedee3")])
    color = g.mix(color, "#d3d3d8", g.math("MULTIPLY", tip, 0.8))
    steel = shaded(g, color, 0.28, "#8a8a90", reach=0.03, own=True)
    well = plain("Well", ("#0d0b0b", "#141111", "#1a1716", "#1a1716"), 0.8, "#808080")
    return [orange, black, red, silver, steel, well]
