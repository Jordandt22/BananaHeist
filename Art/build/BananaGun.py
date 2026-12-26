"""The banana gun: an all-yellow toy pistol, 1.58 studs long, 1.18 high, 0.38 wide, with a banana badge on both sides.

    py -3 Art/kit/make.py BananaGun [--bake]

Measured from Vault/Reference Images/map/banana_gun.png. The muzzle points to -Y; the origin is in the middle of the
grip. One mesh: the game's Tool has a single part, Handle. The trigger does not move.
Numbers below are pixels of the sheet's side view: (across, down), with K making them studs.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from Drill import interp, shrink  # noqa: E402
from Van import in_sight, inset  # noqa: E402

TEX_SIZE = 1024
PREVIEW_RES = (900, 760)
VIEWS = {"front": (0, -1, 0), "side": (1, 0, 0), "back": (0, 1, 0), "threequarter": (1, -0.68, 0.10)}

K = 1.5 / 669
GRIP = (828, 452)                                # the origin, in the side view
BORE_Z = 197.5                                   # height of the muzzle's middle line
LONGER = 36                                      # the orange barrel sticks out this much more than in the picture (creator, 2026-12-26)

(YELLOW, FRAME, BROWN, ORANGE, BORE, GREEN, PIT, VENT, TIP) = range(9)


def Y(px):
    return (px - GRIP[0]) * K


def Z(py):
    return (GRIP[1] - py) * K


# Grip lies on the monkey's RightGripAttachment: beside the grip, so that the hand wraps round it (Art/kit/in_hand.py)
POINTS = {"Grip": (-0.16, 0.05, -0.02), "Muzzle": (0.0, Y(319 - LONGER), Z(BORE_Z))}

# the grip, by height. Its front skin is a banana peel: it starts at ARC on the frame, further down it is the front of the
# grip, and its rear edge (SEAM) lies on the grip as a soft step.
ARC = [(309, 860), (313, 835), (322, 811), (335, 784), (355, 755), (375, 739), (395, 729), (420, 720), (440, 716), (452, 718), (476, 726), (500, 732), (524, 736),
       (548, 741), (600, 744)]
SEAM = [(309, 863), (322, 861), (335, 859), (375, 846.5), (415, 832), (460, 808), (500, 783), (535, 760), (549, 749), (600, 749)]
BACK = [(316, 911), (332, 908), (344, 908), (356, 910), (368, 913), (380, 918), (392, 923), (416, 933), (440, 942), (464, 950), (488, 955), (512, 959), (540, 961), (600, 961)]
WIDE = [(309, 74), (344, 74), (384, 74.5), (404, 75.5), (424, 77.2), (444, 79), (464, 81.3), (484, 82.6), (504, 83.6), (524, 84.3), (600, 84.3)]
STEP = [(480, 3.5), (549, 1.0)]                  # how thick the peel is: it thins out towards the foot
# the brown foot's slanted upper edge: (across, down)
FOOT = [(735, 549), (769, 549.5), (793, 548), (817, 544), (841, 538), (865, 532), (889, 524), (913, 516), (937, 507), (965, 496)]


def smooth_loop(points, per=2):
    """A closed curve through points."""
    out, n = [], len(points)
    for i in range(n):
        p0, p1, p2, p3 = (points[(i + j) % n] for j in (-1, 0, 1, 2))
        for k in range(per):
            t = k / per
            out.append(tuple(0.5 * (2 * p1[c] + (p2[c] - p0[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t * t
                                    + (3 * p1[c] - p0[c] - 3 * p2[c] + p3[c]) * t ** 3) for c in (0, 1)))
    if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(out, out[1:] + out[:1])) < 0:
        out.reverse()
    return out


def outline(corners, longest=90):
    """A closed outline from corners (across, down, radius), in pixels from the origin; big corners get more points."""
    pts = [(a - GRIP[0], GRIP[1] - b, r) for a, b, r in corners]
    out, n = [], len(pts)
    for i, (a, b, r) in enumerate(pts):
        ends = []
        for q in (pts[i - 1], pts[(i + 1) % n]):
            d = math.dist(q[:2], (a, b))
            k = min(r, d * 0.48) / d
            ends.append((a + (q[0] - a) * k, b + (q[1] - b) * k))
        steps = 2 if r < 12 else 3 if r < 24 else 4 if r < 40 else 6
        for k in range(steps + 1):
            t = k / steps
            out.append(tuple((1 - t) ** 2 * ends[0][j] + 2 * t * (1 - t) * (a, b)[j] + t * t * ends[1][j] for j in (0, 1)))
    dense = []
    for p, q in zip(out, out[1:] + out[:1]):
        k = max(1, math.ceil(math.dist(p, q) / longest))
        dense += [(p[0] + (q[0] - p[0]) * j / k, p[1] + (q[1] - p[1]) * j / k) for j in range(k)]
    if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(dense, dense[1:] + dense[:1])) < 0:
        dense.reverse()
    return dense


def peel_section(front, seam, wide, r, step):
    """The peel's cut: round the front from one seam to the other, its edges tucked into the grip."""
    r = min(r, wide - 1)
    end = math.acos(max(-1.0, min(1.0, 1 - (seam - front) / r))) if seam - front < r else math.pi / 2
    half = [(0.0, front), (0.5 * (wide - r), front)]
    half += [(wide - r + r * math.sin(t), front + r - r * math.cos(t)) for t in (end * k / 4 for k in range(5))]
    x, y = half[-1]
    out, on = (math.sin(end), -math.cos(end)), (math.cos(end), math.sin(end))     # away from the grip, and along its skin
    if y < seam - 6:
        half.append((wide, seam - 4))
        x, y = wide, seam - 4
    for ahead, deep in ((2.6, 0.25 * step), (4.0, step), (4.4, step + 3)):
        half.append((x + on[0] * ahead - out[0] * deep, y + on[1] * ahead - out[1] * deep))
    while len(half) < 11:
        half.insert(7, half[6])
    half.append((0.0, half[-1][1]))
    return half + [(-x, y) for x, y in half[-2:0:-1]]


def section(front, back, wide, r_front, r_back, turn=4):
    """The grip cut across, as (x, across) going round: straight sides, round corners."""
    r_front, r_back = (max(0.4, min(r, wide - 1, (back - front) * 0.48)) for r in (r_front, r_back))
    half = [(0.0, front), (0.5 * (wide - r_front), front)]
    for k in range(turn + 1):
        t = math.radians(90 * k / turn)
        half.append((wide - r_front + r_front * math.sin(t), front + r_front - r_front * math.cos(t)))
    for k in range(turn + 1):
        t = math.radians(90 * k / turn)
        half.append((wide - r_back + r_back * math.cos(t), back - r_back + r_back * math.sin(t)))
    half += [(0.5 * (wide - r_back), back), (0.0, back)]
    return half + [(-x, y) for x, y in half[-2:0:-1]]


def build(out_dir):
    import bmesh
    import bpy
    from mathutils import Vector

    import dsart as ds

    parts, mats = [], paints(ds)

    def add(obj):
        parts.append(obj)
        return obj

    def turned(name, profile, axis, mat_of, segs, start="flat", end="flat"):
        """A round part: profile = (along, radius); axis(along, a, b) places a point a, b away from its middle line."""
        rings = [[Vector(axis(d, r * math.sin(2 * math.pi * i / segs), r * math.cos(2 * math.pi * i / segs))) * K for i in range(segs)] for d, r in profile]
        fix = lambda c: c if c is None or isinstance(c, str) else Vector(axis(*c)) * K
        return add(ds.loft(name, rings, mat_of, fix(start), fix(end)))

    def plate(name, corners, half, r, mat, holes=(), pits=(), steps=2, longest=90):
        """A flat piece seen from the side, 2 * half thick, its edges rounded by r. holes: (outline, r) right through it.
        pits: (outline, [(how much wider than the outline, how deep)], material), pressed into both sides."""
        edge = outline(corners, longest)
        bm = bmesh.new()

        def ring(points, x):
            return [bm.verts.new((x * K, a * K, b * K)) for a, b in points]

        def bridge(a, b, m):
            for j in range(len(a)):
                k = (j + 1) % len(a)
                bm.faces.new((a[j], a[k], b[k], b[j])).material_index = m

        ends, inner = [], [[] for _ in holes]
        for s in (1, -1):
            turn = [math.pi / 2 * k / steps for k in range(steps + 1)]
            rows = [ring(shrink(edge, r - r * math.cos(t)), s * (half - r + r * math.sin(t))) for t in turn]
            rows.append(ring(shrink(edge, r + 0.8), s * half))
            for a, b in zip(rows, rows[1:]):
                bridge(a, b, mat)
            ends.append(rows[0])
            for i, (hole, q) in enumerate(holes):
                rows = [ring(inset(hole, -q - 1.2), s * half)]
                rows += [ring(inset(hole, -(q - q * math.cos(t))), s * (half - q + q * math.sin(t))) for t in turn[::-1]]
                for a, b in zip(rows, rows[1:]):
                    bridge(a, b, mat)
                inner[i].append(rows[-1])
            for pit, profile, m in pits:
                rows = [ring(inset(pit, -grow), s * (half - deep)) for grow, deep in profile]
                for i, (a, b) in enumerate(zip(rows, rows[1:])):
                    bridge(a, b, mat if i < 2 else m)
                bm.faces.new(rows[-1]).material_index = m
        for a, b in [ends] + inner:
            bridge(a, b, mat)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.3 * K)        # a doubled point would break the fill below
        for s in (1, -1):
            edges = [e for e in bm.edges if e.is_boundary and all(abs(v.co.x - s * half * K) < 1e-6 for v in e.verts)]
            for f in bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=edges)["geom"]:
                if isinstance(f, bmesh.types.BMFace):
                    f.material_index = mat
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        loose = sum(not e.is_manifold for e in bm.edges)
        print(f"[make] {name}: {loose} open edges")
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        obj = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(obj)
        return add(obj)

    def flat(points):
        """Side-view pixels to (across, up) from the origin, still in pixels."""
        return [(a - GRIP[0], GRIP[1] - b) for a, b in points]

    # ------------------------------------------------------------ the slide, with the badge and three slanted slots
    left = [(412, 152), (421, 118), (446, 104), (480, 110), (524, 138), (584, 166)]
    low = [(571, 343), (501, 310), (451, 260), (423, 206)]
    crescent = left + [(658, 177)] + [(1316 - a, b) for a, b in left[::-1]] + [(1316 - a, b) for a, b in low[::-1]] + [(658, 350)] + low
    crescent = smooth_loop(flat([(304 + a / 2, 70 + b / 2) for a, b in crescent]))
    pits = [(crescent, [(4.6, 0), (3.4, 0), (1.1, 1.1), (0, 4.0), (-1.0, 13), (-3, 16)], PIT)]
    for i in range(3):
        d = 49.7 * i
        slot = outline([(848.5 + d, 120.5, 13), (867.5 + d, 120.5, 13), (808 + d, 232, 13), (786.5 + d, 232, 13)], 300)
        pits.append((slot, [(3.4, 0), (2.2, 0), (0.4, 1.2), (-0.6, 4.6), (-2.4, 5.6)], VENT))
    plate("Slide", [(370, 102, 26), (988, 102, 30), (988, 262.5, 26), (394, 262.5, 10), (385, 273, 10), (370, 273, 18)], 82.5, 11, YELLOW, pits=pits)
    plate("Sight", [(389.5, 83.5, 11), (479, 83.5, 14), (492, 114, 9), (389.5, 114, 9)], 54, 7, YELLOW, steps=2)

    # the banana in the badge: only its outer half
    line = [(523, 136, 7.5), (527.5, 144, 11.5), (534, 153, 14.5), (541, 161, 16.5), (554, 176, 21.5), (575, 191.5, 26.5), (602, 202, 30.2)]
    line = line + [(633, 205.5, 31.5)] + [(1266 - a, b, r) for a, b, r in line[::-1]]
    full = []
    for i, b in enumerate(line[:-1]):            # a point between every two, on a smooth curve
        a, c, d = line[max(i - 1, 0)], line[i + 1], line[min(i + 2, len(line) - 1)]
        full += [b, tuple((9 * (b[j] + c[j]) - a[j] - d[j]) / 16 for j in range(3))]
    line = full + [line[-1]]
    for s in (1, -1):
        rows, colors = [], []
        for i, (a, b, r) in enumerate(line):
            p, q = line[max(i - 1, 0)], line[min(i + 1, len(line) - 1)]
            way = Vector((0, q[0] - p[0], p[1] - q[1])).normalized()
            up = Vector((0, -way.z, way.y))
            mid = Vector((s * 66, a - GRIP[0], GRIP[1] - b))
            high = 4.5 + 0.36 * r
            rows.append([(mid + up * (r * math.sin(t)) + Vector((s * high * math.cos(t), 0, 0))) * K for t in (math.radians(d) for d in range(-105, 106, 30))])
        for i in (0, -1):                        # the round ends
            p = line[i]
            q = line[1 if i == 0 else -2]
            back = Vector((0, p[0] - q[0], q[1] - p[1])).normalized() * (4.5 * K)
            mid = Vector((s * 66, p[0] - GRIP[0], GRIP[1] - p[1])) * K
            cap = [mid + (v - mid) * 0.55 + back for v in rows[i]]
            rows.insert(0, cap) if i == 0 else rows.append(cap)
        n = len(rows)
        bm = bmesh.new()
        grid = [[bm.verts.new(p) for p in row] for row in rows]
        for i, (a, b) in enumerate(zip(grid, grid[1:])):
            for j in range(len(a) - 1):
                bm.faces.new((a[j], a[j + 1], b[j + 1], b[j])).material_index = TIP if i < 7 or i >= n - 8 else YELLOW
        for row in (grid[0], grid[-1]):
            bm.faces.new(row).material_index = TIP
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.normal_update()
        if sum(f.normal.x * f.calc_area() for f in bm.faces) * s < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        me = bpy.data.meshes.new("Banana")
        bm.to_mesh(me)
        bm.free()
        obj = bpy.data.objects.new("Banana", me)
        bpy.context.scene.collection.objects.link(obj)
        add(obj)

    # ------------------------------------------------------------ the muzzle
    along = lambda d, a, b: (a, d - GRIP[0], GRIP[1] - BORE_Z + b)
    profile = [(376, 60)] + [(d - LONGER, r) for d, r in ((334, 60), (326, 58), (320.5, 53), (319, 46), (320, 37.5), (324, 32), (331, 30), (364, 29))]
    turned("Muzzle", profile, along, [ORANGE] * 6 + [BORE] * 2, 28, start=None, end="flat")

    # ------------------------------------------------------------ the frame with its trigger guard, trigger and buttons
    guard = outline([(530, 301.5, 34), (682, 301.5, 26), (687.5, 395, 44), (530, 395, 40)], 60)
    plate("Frame", [(377.5, 240, 15), (377.5, 306.5, 22), (485, 306.5, 14), (488, 434.5, 60), (662, 435.5, 30), (700, 424, 16), (745, 445, 16), (835, 445, 16), (850, 320, 14),
                    (904, 313, 16), (958, 301, 28), (958, 240, 15)], 69, 12, FRAME, holes=[(guard, 9)])
    plate("Trigger", [(618, 290, 3), (690, 290, 3), (687, 318, 14), (674, 354, 24), (648, 381, 24), (606, 391, 15), (587, 376, 12), (600, 362, 12), (617, 342, 18), (621, 316, 14)],
          27, 6.5, ORANGE, steps=2)
    for s in (1, -1):
        across = lambda d, a, b: (s * d, 762 - GRIP[0] + a, GRIP[1] - 304 + b)
        turned("Button", [(62, 34), (73, 34.5), (79, 32.5), (83, 26.5), (85, 15)], across, [GREEN] * 4, 20, start=None, end=(85.6, 0, 0))

    # ------------------------------------------------------------ the grip: body, peel and foot
    def rings(rows, slant=None):
        """rows: (height, section); slant(across, height) gives the real height."""
        return [[Vector((x * K, (y - GRIP[0]) * K, Z(slant(y, h) if slant else h))) for x, y in cut] for h, cut in rows]

    rows = []
    for h, d in ((308, 6), (312.5, 1.4), (318, 0), (344, 0), (368, 0), (392, 0), (416, 0), (440, 0), (476, 0), (500, 0), (524, 0), (549, 0), (572, 4)):
        front = max(interp(ARC, h) + interp([(480, 8), (549, 1.0)], h), 770 - max(0, h - 420) * 0.8)
        rows.append((h, section(front + d, interp(BACK, h) - d, max(interp(WIDE, h) - interp(STEP, h), 70.6) - d, 48, 54)))
    add(ds.loft("Grip", rings(rows), [YELLOW] * (len(rows) - 1)))

    rows = []
    for h in (309.5, 312, 317, 325, 335, 347, 361, 377, 395, 415, 435, 455, 478, 500, 520, 536, 549, 562):
        front, seam, wide = interp(ARC, h), interp(SEAM, h), interp(WIDE, h)
        r = 9 + (51 - 9) * min(1.0, max(0.0, (h - 425) / 45))
        rows.append((h, peel_section(front, max(seam, front + 2), wide - (1.5 if h < 310 else 0), r, interp(STEP, h))))
    add(ds.loft("Peel", rings(rows), [YELLOW] * (len(rows) - 1)))

    foot = [(0, 1.0, 5), (0, 0.0, 0.2), (0, 2.2, -1.7), (0.5, 0, -1.9), (1, 0, -1.3), (1, 13, 2.5), (1, 22, 9), (1, 28, 19), (1, 30, 32)]
    rows = [((part, down), section(741 + d, 962 - d, 84.5 - d, 52 - d * 0.7, 56 - d * 0.7, 5)) for part, down, d in foot]
    add(ds.loft("Foot", rings(rows, lambda y, h: (1 - h[0]) * interp(FOOT, y) + h[0] * 575 + h[1]), [BROWN] * (len(rows) - 1)))

    # ------------------------------------------------------------ all together
    count = {}
    for o in parts:
        count[o.name.split(".")[0]] = count.get(o.name.split(".")[0], 0) + ds.tris(o)
        ds.set_materials(o, mats)                # joining keeps each face's slot only if every part has the slots
        ds.smooth(o, 50)
    print("[make] triangles:", count)
    gun = ds.join(parts, "BananaGun")
    bm = bmesh.new()
    bm.from_mesh(gun.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], ngon_method="EAR_CLIP")
    bm.to_mesh(gun.data)
    bm.free()

    seen = in_sight(gun)

    def detail(face):
        if not seen[face.index]:
            return 0.12
        return {PIT: 0.8, VENT: 0.8, BORE: 0.5}.get(face.material_index, 1.0)

    ds.unwrap_weighted(gun, detail, margin=0.003, size=TEX_SIZE)
    return gun


def paints(ds):
    """In slot order: bright plastic, with light from above and soft shadows where shapes meet painted in."""
    def plain(name, colors, rough, dark, line=None, reach=0.10):
        g = ds.Graph(name)
        color = g.ramp(g.maprange(g.nz, -1.0, 1.0), list(zip((0.05, 0.42, 0.56, 0.80, 1.0), (colors[0], colors[1], colors[1], colors[2], colors[3]))))
        if line:                                 # a thin, darker shadow right beside small steps
            near = g.nodes.new("ShaderNodeAmbientOcclusion")
            near.samples = 16
            near.inputs["Distance"].default_value = 0.018
            color = g.mix(color, g.ramp(near.outputs["AO"], [(0.0, "#ffffff"), (0.03, "#ffffff"), (0.12, line), (0.92, "#ffffff"), (1.0, "#ffffff")]), 1.0, "MULTIPLY")
        ao = g.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 16
        ao.inputs["Distance"].default_value = reach
        # a face with no light at all is buried in another shape: it stays bright, or it bleeds dark along the join
        shade = g.ramp(ao.outputs["AO"], [(0.0, "#ffffff"), (0.03, "#ffffff"), (0.10, dark), (0.80, "#ffffff"), (1.0, "#ffffff")])
        return g.finish(g.mix(color, shade, 1.0, "MULTIPLY"), rough)

    # the yellows are warmer than in the picture on purpose: the game's light makes them greener
    yellow = plain("Yellow", ("#ef9900", "#ffba0a", "#ffc428", "#ffca44"), 0.42, "#e0a030", line="#e0a020")
    frame = plain("Frame", ("#e28300", "#fd9d00", "#ffaa1c", "#ffb232"), 0.42, "#d09030", line="#d89a30")
    brown = plain("Brown", ("#4c260a", "#733c16", "#844c24", "#8c542c"), 0.5, "#a08070")
    orange = plain("Orange", ("#d85600", "#ff7a0c", "#ff9226", "#ff9c32"), 0.4, "#c07040")
    bore = plain("Bore", ("#c24608", "#c94a08", "#c24608", "#c24608"), 0.6, "#a06050", reach=0.2)
    green = plain("Green", ("#388e02", "#4cc008", "#6ed22c", "#82de48"), 0.35, "#80a060")
    pit = plain("Pit", ("#dc7c00", "#f78f00", "#fa960c", "#fa960c"), 0.5, "#d09a40", reach=0.08)
    vent = plain("Vent", ("#ea8b00", "#fd9e04", "#fd9e04", "#fd9e04"), 0.45, "#e0a850", reach=0.05)
    tip = plain("Tip", ("#4e2a14", "#744628", "#855638", "#8c5c40"), 0.5, "#a08070")
    return [yellow, frame, brown, orange, bore, green, pit, vent, tip]
