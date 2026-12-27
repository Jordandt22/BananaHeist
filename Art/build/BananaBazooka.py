"""The banana bazooka: a yellow launcher with a banana rocket in its front, LENGTH studs from end to end.

    py -3 Art/kit/make.py BananaBazooka [--bake]

Measured from Vault/Reference Images/gear/bazooka_side.png (lower drawing; the rocket's rod from the upper one). The rocket
points to -Y; the origin is in the middle of the trigger grip. Two meshes, each with its own maps: BananaBazooka (the
launcher, hollow at both ends) and Rocket, which sits in place in the launcher and has a rod hidden in the tube.
To resize it change LENGTH: everything follows, POINTS too. THICK makes the tube and the rocket fatter than in the picture
at the same length; the grips keep their height and grow only a little wider, since the hand has to fit them.
Numbers below are pixels of the picture: (across, down), with K making them studs. Radii are pixels too.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from BananaGun import section  # noqa: E402
from Drill import interp, shrink  # noqa: E402
from Van import in_sight, rounded  # noqa: E402

LENGTH = 4.8                                     # studs with the rocket in; the monkey is 4.8 tall
BACK, NOSE = 46.5, 1637                          # the two ends in the picture
K = LENGTH / (NOSE - BACK)

TEX_SIZE = 1024
ROCKET_TEX = 512
PREVIEW_RES = (1500, 480)
VIEWS = {"front": (0, -1, 0), "side": (-1, 0, 0), "back": (0, 1, 0), "threequarter": (-1, -0.27, 0.20)}

GRIP = (945, 752)                                # the origin: the middle of the trigger grip
THICK = 2.1                                      # the creator wanted it thicker, twice; 1 is the picture
AXIS = 651 - 33.5 * THICK                        # height of the tube's middle line: its underside stays on the trigger grip
DROP = AXIS + 48.4 * THICK - 665.9               # the rear grip sits under the wider part of the tube
LIFT = 569.1 - (AXIS - 48.4 * THICK), 584 - (AXIS - 33.5 * THICK)      # and the sights on top of it, rear and front
MUZZLE = 1166.5
SEGS = 32

(YELLOW, DARK, BROWN, BORE, BANANA, GREEN, TIP, OLIVE) = range(8)


def fat(r):
    """A radius of the picture, made thicker; the opening at the back grows less, or it would touch the monkey's head."""
    return r * THICK if r <= 52 else 52 * THICK + (r - 52) * min(THICK, 1.33)


def Y(px):
    return (GRIP[0] - px) * K


def Z(py):
    return (GRIP[1] - py) * K


POINTS = {"Grip": (0.0, 0.0, 0.0), "LeftGrip": (0.0, Y(795), Z(745 + DROP)), "Muzzle": (0.0, Y(MUZZLE), Z(AXIS)),
          "BackBlast": (0.0, Y(BACK), Z(AXIS))}


def strap(at, wide=27, r=51.5):
    """A dark band round the rear tube, as steps of the launcher's profile."""
    return [(at, 46.5, DARK), (at, r - 1.8, DARK), (at + 2, r, DARK), (at + wide - 2, r, DARK), (at + wide, r - 1.8, DARK), (at + wide, 46.5, YELLOW)]


STRAPS = (282, 423.5, 661.5)
RIM = (62, 84, 15.5)                             # the thick ring at the back: its middle, its radius, how thick
# the launcher's outline from the bottom of the rear opening, round the back, along the outside and into the muzzle:
# (across, radius, material of the stretch that starts there)
PROFILE = [(292, 33, BORE), (250, 36, BORE), (206, 43.5, BORE), (158, 54, BORE), (112, 65, BORE)]
PROFILE += [(RIM[0] + RIM[2] * math.cos(math.radians(t)), RIM[1] - RIM[2] * math.sin(math.radians(t)), BORE if t < 60 else DARK)
            for t in (35, 65, 100, 140, 180, 220, 260, 298, 332, 356)]
PROFILE += [(78, 83.6, YELLOW), (98, 76.0, YELLOW), (124, 67.4, YELLOW), (154, 59.2, YELLOW), (188, 51.4, YELLOW), (224, 44.4, YELLOW), (262, 38, DARK), (262, 43.5, DARK), (264, 46, DARK), (274, 46, DARK), (276, 43.8, YELLOW), (277.5, 46.5, YELLOW)]
PROFILE += strap(STRAPS[0]) + strap(STRAPS[1]) + strap(STRAPS[2])
PROFILE += [(692, 46.5, YELLOW), (693.5, 44, DARK), (695, 46, DARK), (704, 46, DARK), (706, 43, YELLOW), (708, 46, YELLOW), (713, 48.4, YELLOW), (884, 48.4, YELLOW),
            (891, 46.8, YELLOW), (895.5, 42, YELLOW), (896.5, 33.5, YELLOW), (1145, 33.5, YELLOW), (1146.3, 32.4, YELLOW), (1147.6, 34.8, YELLOW),
            (1156, 34.8, YELLOW), (1157, 33.4, DARK), (1158.2, 35.4, DARK), (1165, 35.4, DARK), (MUZZLE, 34, DARK), (MUZZLE, 29.6, BORE), (1164, 28.4, BORE),
            (1035, 28.4, BORE)]

# the rocket: rod, green collar, banana. The upper drawing is 1.14 times as large as the lower one.
ROD = [(652.5, 4.5), (654.5, 8.5), (660, 11.4), (680, 11.4), (680.6, 10.6), (847.5, 10.6)]
for i in range(4):
    ROD += [(847.7 + 19.5 * i + d, r) for d, r in ((0.0, 22.6), (3.6, 25.7), (15.8, 25.7), (19.3, 22.6))]
ROD += [(926, 21.8), (1172, 21.8)]
COLLAR = [(1168.2, 21.0, 0.0), (1167.4, 39.5, 0.07), (1169, 43.4, 0.10), (1174, 45.6, 0.115), (1190, 41.0, 0.125), (1208, 35.9, 0.125), (1221, 32.2, 0.10),
          (1226.5, 30.6, 0.07), (1228.4, 27.5, 0.03)]
FRUIT = [(1221, 26.5), (1227, 29.6), (1238, 33.8), (1252, 37.2), (1274, 40.6), (1308, 43.9), (1350, 45.8), (1394, 46.5), (1440, 45.8), (1482, 43.9), (1518, 40.3),
         (1550, 35.4), (1580, 29.4), (1600, 24.8), (1608, 23.0)]
STEM = [(1608.6, 23.9), (1617, 23.4), (1626, 21.0), (1632.5, 16.4), (1636, 9.0)]
SAG = [(1226, 1.5), (1298, 3.5), (1394, 5), (1490, 4.5), (1550, 2.5), (1608, 0)]                     # its middle line lies this much lower
RIDGE = [(1221, 0.3), (1274, 1.0), (1482, 1.0), (1608, 0.15)]                                        # how strong its creases are


def build(out_dir):
    import bmesh
    import bpy
    from mathutils import Vector

    import dsart as ds

    mats = paints(ds)
    parts = []

    def add(obj):
        parts.append(obj)
        return obj

    def turned(name, profile, segs, start="flat", end="flat"):
        """A round part on the tube's line: profile = (across, radius, material of the stretch that starts there)."""
        rings = [[Vector((fat(r) * K * math.sin(2 * math.pi * i / segs), Y(x), Z(AXIS) + fat(r) * K * math.cos(2 * math.pi * i / segs)))
                  for i in range(segs)] for x, r, _ in profile]
        return add(ds.loft(name, rings, [m for _, _, m in profile[:-1]], start, end))

    def slab(name, corners, half, r, mat, steps=2, corner=2, up=0.0):
        """An outline seen from the side, 2 * half thick, its edges rounded by r, moved up by up."""
        edge = rounded([(GRIP[0] - a, GRIP[1] - b + up, c) for a, b, c in corners], longest=200, steps=corner)
        ends = [(half - r + r * math.sin(t), r - r * math.cos(t)) for t in (math.pi / 2 * k / steps for k in range(steps + 1))]
        if steps > 1:                            # one more ring keeps the flat side flat to its edge
            ends.append((half, r + 0.8))
        rings = [[Vector((x * K, a * K, b * K)) for a, b in shrink(edge, i)] for x, i in [(-x, i) for x, i in ends[::-1]] + ends]
        obj = add(ds.loft(name, rings, [mat] * (len(rings) - 1)))
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.25 * K)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(obj.data)
        bm.free()
        return obj

    def pad(center, out, along, half, high, corner):
        """One cushion of a grip: center on the grip's skin, out away from it, along its long side."""
        c, u, v = Vector((center[0], GRIP[0] - center[1], GRIP[1] - center[2])), Vector(out), Vector(along)
        w, rings = u.cross(v), []
        for off, i in ((-3.0, 0.0), (high * 0.6, 0.7), (high, 3.4)):
            a, b, q, ring = half[0] - i, half[1] - i, 7.0 - i, []
            for sx, sy, start in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
                for k in range(corner + 1):
                    t = math.radians(start + 90 * k / corner)
                    ring.append((c + u * off + v * (sx * (a - q) + q * math.cos(t)) + w * (sy * (b - q) + q * math.sin(t))) * K)
            rings.append(ring)
        obj = ds.loft("Pad", rings, [BROWN] * 2, start=None)
        if sum(p.normal.dot(u) * p.area for p in obj.data.polygons) < 0:         # open at the back: turn it the right way out
            obj.data.flip_normals()
        return add(obj)

    # ------------------------------------------------------------ the launcher: one turned skin, with rivets on its straps
    turned("Tube", PROFILE, SEGS)
    for at in STRAPS:
        for i in range(6):
            t = math.radians(60 * i)
            out, side = Vector((math.cos(t), 0, math.sin(t))), Vector((-math.sin(t), 0, math.cos(t)))
            mid = Vector((0, Y(at + 13.5), Z(AXIS)))
            rings = [[mid + (out * h + (side * math.cos(a) + Vector((0, 1, 0)) * math.sin(a)) * r) * K for a in (math.pi / 4 * j for j in range(8))]
                     for h, r in ((49.0 * THICK, 8.6), (51.5 * THICK + 1.4, 8.4), (51.5 * THICK + 4.2, 5.4))]
            add(ds.loft("Rivet", rings, [DARK] * 2, None, tuple(mid + out * (51.5 * THICK + 5.4) * K)))

    # ------------------------------------------------------------ the sights, a little wider with the tube
    WIDE, GRIP_WIDE = 1 + (THICK - 1) / 2, 1 + (THICK - 1) / 4
    slab("RearSight", [(771, 528.5, 5), (785, 528.5, 5), (785, 566.5, 2), (857, 566.5, 2), (857, 579, 2), (771, 579, 2)], 12.5 * WIDE, 2.6, DARK, up=LIFT[0])
    slab("RearSight", [(780, 541.5, 3), (830, 541.5, 3), (830, 575, 2), (780, 575, 2)], 10 * WIDE, 2, DARK, 1, 1, up=LIFT[0])
    slab("RearSight", [(812.5, 540.5, 4), (857, 540.5, 4), (857, 572, 2), (812.5, 572, 2)], 12.9 * WIDE, 2.6, DARK, up=LIFT[0])
    slab("FrontSight", [(1124, 519.5, 6.5), (1137.5, 519.5, 6.5), (1137.5, 592, 2), (1124, 592, 2)], 10.5 * WIDE, 3, DARK, 2, 3, up=LIFT[1])
    slab("FrontSight", [(1074, 568, 2), (1138, 568, 2), (1138, 593, 2), (1074, 593, 2)], 11 * WIDE, 2, DARK, 1, 1, up=LIFT[1])
    for a, b in ((1072, 1082.5), (1085, 1095), (1097.5, 1107.5), (1110, 1121.5)):
        slab("FrontSight", [(a, 565.5, 3), (b, 565.5, 3), (b, 592, 2), (a, 592, 2)], 12.8 * WIDE, 2.2, DARK, 1, 1, up=LIFT[1])

    # ------------------------------------------------------------ the two grips on their plates, the trigger and its guard
    top = AXIS + math.sqrt((48.4 * THICK) ** 2 - (34 * WIDE) ** 2)
    slab("Plate", [(739, top, 4), (852, top, 4), (852, 673.5 + DROP, 6), (739, 673.5 + DROP, 6)], 34 * WIDE, 4, DARK)
    top = AXIS + math.sqrt((33.5 * THICK) ** 2 - (32 * WIDE + 1) ** 2)
    slab("Plate", [(897.5, top, 4), (1044.5, top, 4), (1044.5, 661, 6), (897.5, 661, 6)], 32 * WIDE, 4, DARK)
    # the guard is one bar, bent once: down from the plate, round the corner (radius 18.5) and back into the grip
    bar = [(1037.6, 652)] + [(1019.1 + 18.5 * math.cos(t), 694.9 + 18.5 * math.sin(t)) for t in (math.pi / 2 * k / 6 for k in range(7))] + [(962, 713.4)]
    spots = [Vector((0, (GRIP[0] - a) * K, (GRIP[1] - b) * K)) for a, b in bar]
    ways = [(0, -1, 0)] + [(0, -math.cos(t), -math.sin(t)) for t in (math.pi / 2 * k / 6 for k in range(7))] + [(0, 0, -1)]
    edge = [(a * K, b * K) for a, b in rounded([(-6.6, -8, 5), (6.6, -8, 5), (6.6, 8, 5), (-6.6, 8, 5)], longest=99, steps=2)]
    add(ds.sweep("Guard", spots, ways, edge, [DARK] * (len(spots) - 1)))
    slab("Trigger", [(985, 655, 1), (1004.5, 655, 1), (1004, 664, 5), (996, 674, 10), (994.5, 685, 8), (1001.5, 693, 5), (1000.5, 698.5, 4), (995, 698.5, 5),
                     (986, 688, 12), (983.5, 676, 12)], 6.5, 2.6, DARK, 1, 2)
    grips = [(669, [(669, 748, 844), (675, 753.5, 838), (683, 760.5, 830.5), (692, 763.7, 826.4), (795, 763.3, 826)], 813, 794.5, (708.5, 736, 764.3, 790.5)),
             (657, [(657, 898.5, 994), (664, 903, 986), (673, 911, 978.5), (683, 916, 976), (803, 914.3, 974.7)], 822, 944.5, (717, 745, 773.6, 799.6))]
    for top, edges, foot, mid, pads in grips:
        low = DROP if top == 669 else 0.0
        rings = []
        for h, d in [(h, 0.0) for h, _, _ in edges] + [(foot - 10.5, 0.5), (foot - 5.5, 2.8), (foot - 1.6, 7.6), (foot, 14.0)]:
            a, b = interp([(e[0], e[1]) for e in edges], h) + d, interp([(e[0], e[2]) for e in edges], h) - d
            rings.append([Vector((x * K, (GRIP[0] - y) * K, Z(h + low))) for x, y in section(a, b, 30.0 * GRIP_WIDE - d, 8.5, 8.5, 2)])
        add(ds.loft("Grip", rings, [BROWN] * (len(rings) - 1)))
        front, back = max(e[2] for e in edges[-2:]), min(e[1] for e in edges[-2:])
        for h in pads:
            tall = 10.8 if h == pads[-1] else 12.8
            for s in (1, -1):
                pad((s * 30.0 * GRIP_WIDE, mid, h + low), (s, 0, 0), (0, 1, 0), (23.0, tall), 2.8, 2)
            pad((0, front - 0.6, h + low), (0, -1, 0), (1, 0, 0), (21.0 * GRIP_WIDE, tall), 1.2, 2)
            pad((0, back + 0.6, h + low), (0, 1, 0), (1, 0, 0), (21.0 * GRIP_WIDE, tall), 1.2, 2)

    launcher = finish(ds, parts, mats, "BananaBazooka", TEX_SIZE, {BORE: 0.45})

    # ------------------------------------------------------------ the rocket
    parts = []
    turned("Rod", [(x, r, OLIVE) for x, r in ROD], 16, end=None)

    def fluted(rows, lobes, cut, mat_of, start="flat", end="flat"):
        """Rings with soft bulges and creases: rows = (across, radius, depth, how much lower its middle lies);
        cut = (how far through one bulge, how deep there) from crease to crease; depth(angle) may vary round the ring."""
        rings = []
        for x, r, depth, low in rows:
            ring = []
            for i in range(lobes):
                for part, deep in cut:
                    t = 2 * math.pi * (i + part - 0.5) / lobes           # a bulge points straight up, and to each side
                    near = i if part < 0.5 else i + 1
                    d = depth(2 * math.pi * (near - 0.5) / lobes) if callable(depth) else depth
                    q = r * (1 - d * deep) * K * THICK
                    ring.append(Vector((q * math.sin(t), Y(x), Z(AXIS + low * THICK) + q * math.cos(t))))
            rings.append(ring)
        return add(ds.loft("Fruit" if lobes == 8 else "Collar", rings, mat_of, start, end))

    fluted([(x, r, d, 0) for x, r, d in COLLAR], 12, [(0, 1), (0.22, 0.18), (0.5, 0), (0.78, 0.18)], [GREEN] * (len(COLLAR) - 1), end=None)

    def crease(x):
        """How deep the banana's creases are: the pair just below the sides is the one that shows in the picture."""
        k = interp(RIDGE, x)
        return lambda t: k * (0.085 if abs(math.cos(t) + math.cos(math.radians(67.5))) < 0.05 else 0.035)

    rows = [(x, r, crease(x), interp(SAG, x)) for x, r in FRUIT] + [(x, r, 0.0, 0.0) for x, r in STEM]
    fluted(rows, 8, [(0, 1), (0.10, 0.36), (0.30, 0.02), (0.70, 0.02), (0.90, 0.36)], [BANANA] * (len(FRUIT) - 1) + [TIP] * len(STEM), end=(0, Y(NOSE), Z(AXIS)))
    rocket = finish(ds, parts, mats, "Rocket", ROCKET_TEX, {OLIVE: 0.8})
    rocket["tex_size"] = ROCKET_TEX
    return [launcher, rocket]


def finish(ds, parts, mats, name, size, weights):
    """Joins the parts into one mesh, with texture space by what can be seen."""
    import bmesh
    count = {}
    for o in parts:
        count[o.name.split(".")[0]] = count.get(o.name.split(".")[0], 0) + ds.tris(o)
        ds.set_materials(o, mats)                # joining keeps each face's slot only if every part has the slots
        ds.smooth(o, 50)
    print(f"[make] {name} triangles:", count)
    obj = ds.join(parts, name)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], ngon_method="EAR_CLIP")
    bm.to_mesh(obj.data)
    bm.free()
    seen = in_sight(obj)
    ds.unwrap_weighted(obj, lambda f: weights.get(f.material_index, 1.0) if seen[f.index] else 0.12, margin=0.003, size=size)
    return obj


def paints(ds):
    """In slot order: bright plastic with light from above and soft shadows painted in. The shadows look only at the mesh
    itself, so the rocket leaves no mark on the launcher and its rod is not dark from the tube."""
    def plain(name, colors, rough, dark, line=None, reach=0.10):
        g = ds.Graph(name)
        color = g.ramp(g.maprange(g.nz, -1.0, 1.0), list(zip((0.05, 0.42, 0.56, 0.80, 1.0), (colors[0], colors[1], colors[1], colors[2], colors[3]))))
        # line: a thin, darker shadow right beside small steps and in creases
        for shade, far in ((line, 0.018), (dark, reach)):
            if shade:
                ao = g.nodes.new("ShaderNodeAmbientOcclusion")
                ao.samples = 16
                ao.only_local = True
                ao.inputs["Distance"].default_value = far
                # a face with no light at all is buried in another shape: it stays bright, or it bleeds dark along the join
                stops = [(0.0, "#ffffff"), (0.03, "#ffffff"), (0.12, shade), (0.90, "#ffffff"), (1.0, "#ffffff")]
                color = g.mix(color, g.ramp(ao.outputs["AO"], stops), 1.0, "MULTIPLY")
        return g.finish(color, rough)

    # the yellows are warmer than in the picture on purpose: the game's light makes them greener (as on the banana gun)
    yellow = plain("Yellow", ("#ef9900", "#ffba0a", "#ffc428", "#ffca44"), 0.42, "#e0a030", line="#c89030")
    dark = plain("Dark", ("#232427", "#3b3d40", "#4b4d51", "#56585c"), 0.45, "#7c7c80", line="#707074")
    brown = plain("Brown", ("#45230e", "#6b3a1b", "#7a4524", "#845030"), 0.55, "#a08070", line="#8a6450")
    bore = plain("Bore", ("#0d0d0e", "#121213", "#161618", "#161618"), 0.8, "#808080")
    banana = plain("Banana", ("#f2aa00", "#ffd41c", "#ffdd36", "#ffe34c"), 0.40, "#ecc050", line="#d09a28")
    green = plain("Green", ("#355f02", "#5c9406", "#72ab16", "#80b828"), 0.45, "#88a060", line="#6c8a48")
    tip = plain("Tip", ("#45230e", "#6b3a1b", "#7a4828", "#845234"), 0.5, "#a08070")
    olive = plain("Olive", ("#363a1c", "#535930", "#656c40", "#70774a"), 0.5, "#90907c", line="#808468")
    return [yellow, dark, brown, bore, banana, green, tip, olive]
