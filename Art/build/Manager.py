"""The bank manager: 5.2 studs to the top of his hair, facing -Y, in the reference's A-pose.

    py -3 Art/kit/make.py Manager [--bake]

Measured from Vault/Reference Images/characters/civilian_manager.png (125 pixels a stud, front and side view). Built like
the round guard: soft shapes are distance fields turned into even quads (kit/human.py), hard ones are lofts. Mirrored
left to right, except his raised eyebrow and the glint in his eyes.
"""
import math

TEX_SIZE = 1024
PREVIEW_RES = (900, 1000)

(SKIN, NOSE, LID, WHITE, PUPIL, LINE, HAIR, GREY, SUIT, VEST, SHIRT, TIE, GOLD, SHOE, BROW) = range(15)

ARM = (0.60, 0.0, -0.80)                         # 37 degrees out from straight down
SHOULDER = (0.74, 0.18, 2.98)

# the jacket's front edge: how far from the middle, and how far forward, by height
EDGE_Z = [1.40, 1.50, 1.56, 1.62, 1.70, 1.90, 2.10, 2.30, 2.50, 2.70, 3.20, 3.40, 3.60]
EDGE_X = [0.95, 0.76, 0.66, 0.61, 0.575, 0.52, 0.465, 0.42, 0.385, 0.37, 0.365, 0.375, 0.39]
FRONT_Z = [1.40, 1.50, 1.60, 1.80, 2.00, 2.20, 2.40, 2.60, 2.80, 3.00, 3.20, 3.30, 3.40, 3.60]
FRONT_Y = [-0.72, -0.80, -0.87, -0.95, -0.985, -0.985, -0.945, -0.88, -0.78, -0.62, -0.48, -0.40, -0.32, -0.20]


# ---------------------------------------------------------------- the R15 rig (kit/rig15.py), in the A-pose above

on_arm = lambda d: tuple(s + a * d for s, a in zip(SHOULDER, ARM))
RIG = {
    "joints": {"LowerTorso": (0, 0.0, 1.50), "UpperTorso": (0, 0.0, 1.72), "Head": (0, 0.02, 3.46),
               "UpperArm": SHOULDER, "LowerArm": on_arm(0.58), "Hand": on_arm(1.14),
               "UpperLeg": (0.436, 0.03, 1.20), "LowerLeg": (0.434, 0.05, 0.76), "Foot": (0.450, 0.08, 0.38)},
    "arm_turn": 4,                               # the build prints how close the arms come to the jacket
    "points": {"HatAttachment": ("Head", (0, 0.25, 5.18)), "GripAttachment": ("Hand", (1.62, 0.10, 1.55)),
               "ShoulderAttachment": ("UpperArm", (0.86, 0.18, 3.15)),
               "BodyBackAttachment": ("UpperTorso", (0, 0.62, 3.20))},     # the keycard: where his back is upright
    "root": {"size": [2.0, 2.0, 1.0], "centre": [0, 2.40, 0]},              # Roblox studs, HumanoidRootPart
}


def rig_weights(co, shell, tris):
    """Which bones move each vertex, by the piece it belongs to, and which parts that piece may be cut into."""
    import numpy as np

    names = ["LowerTorso", "UpperTorso", "Head", "UpperArm", "LowerArm", "Hand", "UpperLeg", "LowerLeg", "Foot"]
    ix = {n: i for i, n in enumerate(names)}
    W, own = np.zeros((len(co), len(names))), np.zeros((len(co), len(names)))
    P = np.abs(co * [1, 0, 0]) + co * [0, 1, 1]  # the +X half
    ramp = lambda v, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
    along = (P - np.array(SHOULDER)) @ np.array(ARM)
    found = {}

    for s in range(shell.max() + 1):
        v = np.where(shell == s)[0]
        p, lo, hi = P[v], P[v].min(0), P[v].max(0)

        def put(**weights):
            for n, w in weights.items():
                W[v, ix[n]] = w
                own[v, ix[n]] = 1

        if (lo[2] + hi[2]) / 2 > 3.65:
            kind = "head"                        # the whole head turns in the collar, moustache and all
            put(Head=1)
        elif hi[2] < 0.60 and lo[2] < 0.20:
            kind = "shoe"
            put(Foot=1)
        elif lo[0] > 0.50 and along[v].max() > 0.95:
            if along[v].max() > 1.50:
                kind = "hand"
                hand = ramp(along[v], 1.12, 1.26)
                put(LowerArm=1 - hand, Hand=hand)
            elif along[v].min() > 0.90:
                kind = "cuff"
                put(LowerArm=1)
            else:
                kind = "sleeve"
                fore = ramp(along[v], 0.40, 0.76)
                put(UpperArm=1 - fore, LowerArm=fore)
        elif hi[2] < 0.70:
            kind = "hem"
            put(LowerLeg=1)
        elif hi[2] < 1.90 and lo[2] < 1.30:
            kind = "trousers"
            far = np.hypot((p[:, 0] - 0.436) / 0.42, (p[:, 1] - 0.05) / 0.52)   # the leg is what stands under it
            leg = (1 - ramp(p[:, 2], 1.02, 1.42)) * (1 - ramp(far, 1.02, 1.40))
            shin = 1 - ramp(p[:, 2], 0.60, 0.92)
            put(LowerTorso=1 - leg, UpperLeg=leg * (1 - shin), LowerLeg=leg * shin)
        else:
            kind = "jacket and shirt"            # everything on the chest bends the same way, so nothing slides apart
            z = p[:, 2] if (hi - lo).max() > 0.30 else np.full(len(p), p[:, 2].mean())      # a button stays stiff
            low = 0.95 * (1 - ramp(z, 1.60, 2.05))
            put(UpperTorso=1 - low, LowerTorso=low)
        found[kind] = found.get(kind, 0) + 1
    print("[rig15] pieces:", found)
    return names, W, own


def build(out_dir):
    import bmesh
    import bpy
    import numpy as np
    from mathutils import Vector

    import dsart as ds
    import human as hu
    import sdfmesh as sm
    from human import Field, cull, mirrored, pchip, quads, smax, smin, stack

    nowhere = ((0, 0, 0), (0, 0, 0))             # a field that is only asked, never meshed, needs no box
    parts = []

    def both(obj):
        parts.extend((obj, mirrored(obj)))

    def tube(name, points, radii, side, segs, per=3, mat=0, flat=1.0):
        """A round bar along a smooth curve, with round ends; flat squashes it along side."""
        path = ds.spline(points, per)
        rad = np.interp(np.linspace(0, len(points) - 1, len(path)), range(len(points)), radii)
        u, rows, n = Vector(side), [], len(path)
        tips = []
        for i, (p, r) in enumerate(zip(path, rad)):
            t = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
            u = (u - t * u.dot(t)).normalized()
            v = t.cross(u)
            ring = ds.ellipse_ring(p, u, v, r * flat, r, segs)
            if i in (0, n - 1):
                way = -1 if i == 0 else 1
                caps = [ds.ellipse_ring(p + t * (way * r * math.sin(a)), u, v, r * flat * math.cos(a), r * math.cos(a), segs)
                        for a in (math.radians(32), math.radians(64))]
                tips.append(p + t * way * r)
                rows += caps[::-1] + [ring] if i == 0 else [ring] + caps
            else:
                rows.append(ring)
        return ds.loft(name, rows, [mat] * (len(rows) - 1), start=tips[0], end=tips[1])

    def sheet(name, rows, mat):
        """An open cloth: rows of points, all the same length, facing away from his middle."""
        bm = bmesh.new()
        vs = [[bm.verts.new(p) for p in row] for row in rows]
        for a, b in zip(vs, vs[1:]):
            for j in range(len(a) - 1):
                f = bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
                f.material_index = mat
        bm.normal_update()
        if sum(f.normal.dot(f.calc_center_median() - Vector((0, 0, f.calc_center_median().z))) * f.calc_area() for f in bm.faces) < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])          # outward, away from his middle
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        obj = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(obj)
        return obj

    # ------------------------------------------------------------ head and ears

    skull = stack([(3.280, 0, 0.330, -0.340, 0.360), (3.420, 0, 0.395, -0.480, 0.410), (3.550, 0, 0.430, -0.515, 0.440),
                   (3.700, 0, 0.455, -0.520, 0.480), (3.850, 0, 0.472, -0.510, 0.505), (4.000, 0, 0.485, -0.490, 0.530),
                   (4.150, 0, 0.490, -0.460, 0.555), (4.300, 0, 0.487, -0.425, 0.580), (4.450, 0, 0.475, -0.380, 0.600),
                   (4.600, 0, 0.455, -0.340, 0.600), (4.700, 0, 0.435, -0.300, 0.585), (4.800, 0, 0.395, -0.235, 0.550),
                   (4.890, 0, 0.320, -0.120, 0.480), (4.960, 0, 0.220, 0.000, 0.380)], p=2.25)
    skull_f = Field(skull, (-0.62, -0.62, 3.20), (0.62, 0.72, 5.08))
    head = quads("Head", skull_f, 760, SKIN, h=0.026)

    def on(field, x, z, lo=-1.4, hi=0.3):
        """Where a shape is, straight behind a point of the front view."""
        ys = np.linspace(lo, hi, 2401)
        inside = field(np.stack([np.full(2401, x), ys, np.full(2401, z)], 1)) < 0
        return np.array([x, ys[np.argmax(inside)], z])

    ear = sm.Ellipsoid((0.505, 0.420, 4.115), (0.125, 0.172, 0.232), axis=(0.06, 0.10, 1), side=(1, -0.35, 0))
    dish = sm.Ellipsoid((0.635, 0.380, 4.135), (0.070, 0.105, 0.150), axis=(0.06, 0.10, 1), side=(1, -0.35, 0))
    ear_f = Field(lambda P: smax(ear(P), -dish(P), 0.060), (0.30, 0.18, 3.84), (0.72, 0.66, 4.40), sym=False)
    both(cull(quads("Ear", ear_f, 200, SKIN, h=0.016, tries=2), (skull_f, 0.03)))

    # ------------------------------------------------------------ hair: grey temples under five locks combed back

    hem_y = lambda y: np.interp(y, [0.24, 0.32, 0.50, 0.60], [4.150, 4.060, 3.770, 3.700])
    temples = stack([(3.660, 0, 0.440, -0.400, 0.530), (3.800, 0, 0.475, -0.400, 0.660), (3.950, 0, 0.505, -0.400, 0.770),
                     (4.100, 0, 0.522, -0.400, 0.850), (4.300, 0, 0.532, -0.400, 0.900), (4.500, 0, 0.538, -0.360, 0.900),
                     (4.650, 0, 0.530, -0.320, 0.860), (4.800, 0, 0.495, -0.250, 0.780)], p=2.0)

    def grey_fn(P):
        y, z = P[:, 1], P[:, 2]
        d = smin(skull(P) - 0.034, temples(P), 0.02)
        return smax(smax(smax(d, 0.150 - y, 0.030), hem_y(y) - z, 0.035), z - 4.72, 0.02)

    grey_f = Field(grey_fn, (-0.60, 0.08, 3.62), (0.60, 0.96, 4.86))
    grey = quads("Grey", grey_f, 460, GREY, h=0.018)

    def strand(name, line, depth, thick, segs):
        """The wide lock on top: line runs from the front to the nape, each (y, z on the outline in the side view, how far
        it reaches from the middle). Its back is round and its sides go straight in."""
        grid, n = [], len(line)
        for i, (y, z, w) in enumerate(line):
            a, b = line[max(i - 1, 0)], line[min(i + 1, n - 1)]
            t = Vector((0, b[0] - a[0], b[1] - a[1])).normalized()
            into, o = Vector((0, t.z, -t.y)), Vector((0, y, z))
            soft = min(1.0, 0.35 + 0.16 * min(i, n - 1 - i))                     # the ends are thin
            half = []
            for k in range(segs + 1):
                a = math.radians(90 * k / segs)
                half.append(o + into * (depth * soft * (1 - max(math.cos(a), 0.0) ** 0.85)) + Vector((w * math.sin(a) ** 0.85, 0, 0)))
            half.append(o + into * (thick * soft) + Vector((w, 0, 0)))
            grid.append([Vector((-q.x, q.y, q.z)) for q in half[:0:-1]] + half)
        return sheet(name, grid, HAIR)

    def bundle(name, rows, segs=14):
        """A closed lock with round ends: rows are (y, z of its outer edge, y, z of its inner edge, its middle and its half
        width across the head)."""
        rows = [[float(v) for v in r] for r in rows]
        mids = [Vector((r[4], (r[0] + r[2]) / 2, (r[1] + r[3]) / 2)) for r in rows]
        rings = []
        turn = [2 * math.pi * k / segs for k in range(segs)]
        soft = lambda v: math.copysign(abs(v) ** 0.86, v)
        def ring(m, r, k):
            v = Vector((0, (r[0] - r[2]) / 2, (r[1] - r[3]) / 2))
            return [m + Vector((r[5] * k * soft(math.cos(a)), 0, 0)) + v * (k * soft(math.sin(a))) for a in turn]
        ends = []
        for m, nxt, r in ((mids[0], mids[1], rows[0]), (mids[-1], mids[-2], rows[-1])):
            out_ = (m - nxt).normalized() * min(r[5], 0.085)
            ends.append(([ring(m + out_ * math.sin(a), r, math.cos(a)) for a in (math.radians(68), math.radians(38))], m + out_))
        rings = ends[0][0] + [ring(m, r, 1.0) for m, r in zip(mids, rows)] + ends[1][0][::-1]
        return ds.loft(name, rings, [HAIR] * (len(rings) - 1), start=ends[0][1], end=ends[1][1])

    middle = [(-0.020, 4.845, 0.170), (-0.100, 4.822, 0.185), (-0.165, 4.830, 0.200), (-0.200, 4.900, 0.215), (-0.190, 4.990, 0.225),
              (-0.130, 5.070, 0.235), (-0.030, 5.125, 0.242), (0.090, 5.165, 0.248), (0.240, 5.180, 0.250), (0.420, 5.155, 0.250),
              (0.600, 5.085, 0.245), (0.770, 4.980, 0.235), (0.910, 4.840, 0.222), (1.010, 4.670, 0.206), (1.060, 4.470, 0.190),
              (1.060, 4.270, 0.176), (1.010, 4.080, 0.165), (0.920, 3.920, 0.158), (0.800, 3.790, 0.152), (0.660, 3.690, 0.148),
              (0.540, 3.645, 0.144), (0.460, 3.640, 0.140)]
    middle = middle[:8] + [tuple(v) for v in ds.spline(middle[8:], 2)]
    top = strand("HairMiddle", middle, 0.150, 0.24, 6)
    line = [(0.000, 5.010, 0.270, 0.145), (0.120, 5.043, 0.272, 0.150), (0.260, 5.056, 0.274, 0.152), (0.420, 5.045, 0.274, 0.154),
            (0.580, 5.000, 0.272, 0.153), (0.740, 4.920, 0.268, 0.150), (0.870, 4.800, 0.260, 0.146), (0.960, 4.650, 0.250, 0.142),
            (1.010, 4.470, 0.238, 0.138), (1.010, 4.280, 0.226, 0.134), (0.970, 4.100, 0.214, 0.132), (0.890, 3.945, 0.200, 0.130),
            (0.780, 3.820, 0.186, 0.130), (0.660, 3.730, 0.172, 0.128), (0.570, 3.685, 0.160, 0.124)]
    second = []
    for i, (y, z, xc, w) in enumerate(line):
        a, b = line[max(i - 1, 0)], line[min(i + 1, len(line) - 1)]
        t = Vector((b[0] - a[0], 0, b[1] - a[1])).normalized()
        second.append((y, z, y + t.z * 0.22, z - t.x * 0.22, xc, w))
    outer = [(0.210, 4.900, 0.210, 4.655, 0.345, 0.185), (0.320, 4.950, 0.330, 4.655, 0.355, 0.195), (0.460, 4.963, 0.450, 4.625, 0.362, 0.205),
             (0.620, 4.915, 0.560, 4.558, 0.365, 0.210), (0.780, 4.790, 0.645, 4.455, 0.362, 0.212), (0.895, 4.610, 0.695, 4.330, 0.355, 0.208),
             (0.950, 4.400, 0.712, 4.190, 0.345, 0.202), (0.945, 4.200, 0.695, 4.060, 0.330, 0.194), (0.885, 4.020, 0.650, 3.940, 0.310, 0.186),
             (0.790, 3.880, 0.590, 3.840, 0.284, 0.174), (0.680, 3.775, 0.535, 3.760, 0.252, 0.160), (0.590, 3.705, 0.500, 3.700, 0.220, 0.145)]
    parts.append(top)
    both(bundle("HairSecond", second))
    both(bundle("HairOuter", outer))

    # ------------------------------------------------------------ face

    nose = sm.Ellipsoid((0, -0.655, 4.135), (0.213, 0.240, 0.195), axis=(0, 0.12, 1))
    nose_f = Field(nose, (-0.3, -1.0, 3.85), (0.3, -0.3, 4.40))
    parts.append(cull(quads("Nose", nose_f, 170, NOSE, h=0.024, tries=2), (skull_f, 0.02)))

    # the eyes are shallow lenses that lean with the face; e_x, e_f, e_u: across, forward and up
    out, lean = math.radians(20), math.radians(13)
    e_x = Vector((math.cos(out), math.sin(out), 0))
    e_f = Vector((math.sin(out) * math.cos(lean), -math.cos(out) * math.cos(lean), math.sin(lean)))
    e_u = e_f.cross(e_x)
    eye_r = (0.138, 0.080, 0.190)
    eye_c = Vector(on(skull_f, 0.193, 4.410)) + e_f * 0.002

    def lens(u, f, w, grow=0.0):
        """A point of the unit ball -> on the eyeball (grow: that much bigger)."""
        return eye_c + e_x * (u * (eye_r[0] + grow)) + e_f * (f * (eye_r[1] + grow)) + e_u * (w * (eye_r[2] + grow))

    def ball(name, pole, stops, mats, segs, end):
        """Rings of the eyeball round a pole: stops are (angle from the pole, how much bigger)."""
        pole = Vector(pole).normalized()
        s = pole.cross(Vector((1, 0, 0))).normalized()
        t = pole.cross(s)
        rings = []
        for ang, grow in stops:
            c, r = math.cos(ang), math.sin(ang)
            rings.append([lens(*(pole * c + (s * math.cos(2 * math.pi * i / segs) + t * math.sin(2 * math.pi * i / segs)) * r),
                               grow) for i in range(segs)])
        return ds.loft(name, rings, mats, start=None, end=lens(*pole, end))

    white = ball("Eye", (0, 1, 0), [(math.radians(a), 0.0) for a in (100, 86, 72, 58, 43, 28, 14)], [WHITE] * 6, 20, 0.0)
    both(cull(white, (skull_f, 0.02)))
    # half shut: the lid's edge runs level across the middle of the eye, with a thick dark lash line
    lid_edge = math.radians(89)
    stops = [(lid_edge, -0.004), (lid_edge, 0.018), (lid_edge - math.radians(6), 0.022), (lid_edge - math.radians(8), 0.017)]
    stops += [(lid_edge * k, 0.018) for k in (0.76, 0.60, 0.44, 0.28, 0.14)]
    both(cull(ball("Lid", (0, 0.095, 1.0), stops, [LINE] * 3 + [LID] * 5, 24, 0.018), (skull_f, 0.02)))

    def on_eye(x, z, lift):
        """The front of the eyeball at this x and z, seen from the front."""
        o = Vector((x, 0, z)) - eye_c
        a = [Vector((0, 1, 0)).dot(e) / r for e, r in zip((e_x, e_f, e_u), eye_r)]
        b = [o.dot(e) / r for e, r in zip((e_x, e_f, e_u), eye_r)]
        A, B, C = sum(i * i for i in a), sum(i * j for i, j in zip(a, b)), sum(j * j for j in b) - 1
        q = Vector((x, (-B - math.sqrt(max(B * B - A * C, 0.0))) / A, z))
        n = sum((e * ((q - eye_c).dot(e) / r ** 2) for e, r in zip((e_x, e_f, e_u), eye_r)), Vector())
        return q + n.normalized() * lift

    def dot(name, cx, cz, r, lift, mat, segs):
        """A round spot lying on the eyeball, with a small rim so it never floats."""
        rings = [[on_eye(cx + r * k * math.cos(2 * math.pi * i / segs), cz + r * k * math.sin(2 * math.pi * i / segs),
                         lift * rim) for i in range(segs)] for k, rim in ((1.02, -1.0), (0.96, 1.0), (0.55, 1.0))]
        return ds.loft(name, rings, [mat] * 2, start=None, end=on_eye(cx, cz, lift))

    both(dot("Pupil", 0.158, 4.383, 0.072, 0.007, PUPIL, 18))
    glint = dot("Glint", 0.158 - 0.028, 4.392, 0.013, 0.011, WHITE, 8)
    parts.append(mirrored(glint))
    bpy.data.objects.remove(glint)
    parts.append(dot("Glint", 0.158 + 0.028, 4.392, 0.013, 0.011, WHITE, 8))       # the same side on both, as light is

    # thick eyebrows, one raised
    for name, side, line in (("BrowLow", -1, [(0.105, 4.612), (0.165, 4.660), (0.245, 4.675), (0.325, 4.625)]),
                             ("BrowHigh", 1, [(0.110, 4.722), (0.175, 4.768), (0.250, 4.755), (0.318, 4.675)])):
        pts = [on(skull_f, x, z) + np.array([0.010 * (x > 0.3), -0.016, 0]) for x, z in line]
        parts.append(tube(name, [(p[0] * side, p[1], p[2]) for p in pts], [0.050, 0.060, 0.056, 0.036], (0, 1, 0.2), 10,
                          mat=BROW, flat=0.75))

    # the moustache: two thick horns that meet under the nose and end in a curl
    curl = [(0.020, -0.650, 3.965, 0.100), (0.100, -0.655, 3.930, 0.165), (0.220, -0.645, 3.875, 0.205),
            (0.360, -0.615, 3.785, 0.222), (0.500, -0.585, 3.710, 0.215), (0.640, -0.560, 3.655, 0.195),
            (0.780, -0.535, 3.645, 0.172), (0.900, -0.510, 3.690, 0.150), (0.985, -0.490, 3.790, 0.125),
            (1.007, -0.475, 3.900, 0.108), (0.975, -0.465, 4.000, 0.095), (0.900, -0.465, 4.066, 0.082),
            (0.815, -0.470, 4.070, 0.072), (0.757, -0.480, 4.022, 0.066), (0.760, -0.490, 3.978, 0.062)]
    both(cull(tube("Moustache", [(c[0] * 1.05, c[1], c[2]) for c in curl], [c[3] for c in curl], (0, 1, 0), 14, per=2, mat=HAIR, flat=0.86),
              (nose_f, 0.03)))

    # ------------------------------------------------------------ the open jacket: a solid body with a slot down the front

    edge_x, front_y = pchip(EDGE_Z, EDGE_X), pchip(FRONT_Z, FRONT_Y)
    coat = [(1.440, 1.055, 0.955), (1.600, 1.080, 0.965), (1.800, 1.060, 0.945), (2.000, 1.020, 0.910), (2.200, 0.955, 0.860),
            (2.400, 0.875, 0.795), (2.600, 0.800, 0.715), (2.800, 0.735, 0.655), (3.000, 0.695, 0.620), (3.200, 0.655, 0.590),
            (3.300, 0.600, 0.560), (3.400, 0.520, 0.520), (3.470, 0.460, 0.480)]
    rows = []
    for z, hw, yb in coat:                               # the front that puts the open edge where the sheet has it
        r = (1 - min(float(edge_x(z)) / hw, 0.9) ** 2.2) ** (1 / 2.2)
        rows.append((z, 0, hw, (2 * float(front_y(z)) - yb * (1 - r)) / (1 + r), yb))
    body = stack(rows, p=2.2)
    s0, arm_v = np.array(SHOULDER), np.array(ARM)
    slope = sm.Cone((0.400, 0.100, 3.225), (0.740, 0.178, 3.012), 0.205, 0.204, flat=1.36)

    def shell_fn(P):
        return smin(body(P), slope(P), 0.10)

    def coat_fn(P):
        slot = smax(np.abs(P[:, 0]) - edge_x(P[:, 2]), P[:, 1] + 0.20, 0.02)
        return smax(smax(shell_fn(P), -slot, 0.040), 1.495 - P[:, 2], 0.045)

    shell_f = Field(shell_fn, *nowhere)
    coat_f = Field(coat_fn, *nowhere)
    half_w, back_y = pchip([c[0] for c in coat], [c[1] for c in coat]), pchip([c[0] for c in coat], [c[2] for c in coat])
    front_c = pchip([r[0] for r in rows], [r[3] for r in rows])
    heights = [1.492, 1.505, 1.535, 1.580, 1.640, 1.730, 1.860, 2.020, 2.200, 2.380, 2.550, 2.700, 2.800, 2.880, 2.960, 3.040, 3.110, 3.170,
               3.220, 3.265, 3.310, 3.390]
    grid = []
    for z in heights:
        w, c, h = float(half_w(z)), (float(front_c(z)) + float(back_y(z))) / 2, (float(back_y(z)) - float(front_c(z))) / 2
        k = 0.968 if z == heights[0] else 0.990 if z == heights[1] else 1.0     # the hem turns under
        a0 = math.asin(min(float(edge_x(z)) / w, 0.95) ** 1.1)
        row = []
        for i in range(23):
            a = a0 + (math.pi - a0) * (i / 22) ** 0.94
            row.append((w * k * abs(math.sin(a)) ** (1 / 1.1) if i < 22 else 0.0, c - h * k * math.copysign(abs(math.cos(a)) ** (1 / 1.1), math.cos(a)), z))
        if z > 2.5:                                      # out onto the shoulders: straight out until the cloth ends
            k = np.linspace(0.6, 2.2, 1601)
            for i, (x, y, _) in enumerate(row[1:], 1):
                q = np.stack([x * k, c + (y - c) * k, np.full(1601, z)], 1)
                far = k[np.nonzero(shell_f(q) < 0)[0][-1]]
                row[i] = (x * far, c + (y - c) * far, z)
        grid.append([Vector(q) for q in row])
    for row in grid:                                     # the front edge turns back to the waistcoat
        e, n = row[0], (row[1] - row[0]).normalized()
        row[0] = e + n * 0.020 + Vector((0, 0.002, 0))
        row[:0] = [e + Vector((0.030, 0.120, 0)), e + Vector((0.004, 0.030, 0)), e + Vector((0.004, 0.008, 0))]
    under = [q * 0.90 + Vector((0, 0, 0.155 + 0.05)) for q in grid[0]]
    both(sheet("Jacket", [under] + grid, SUIT))

    # ------------------------------------------------------------ waistcoat, with the shirt painted in its neckline

    vest_y = pchip([1.40, 1.50, 1.60, 1.80, 2.00, 2.20, 2.40, 2.60, 2.80, 3.00, 3.20, 3.36, 3.50],
                   [-0.90, -0.98, -1.055, -1.12, -1.145, -1.13, -1.08, -1.00, -0.87, -0.72, -0.56, -0.47, -0.42])

    def vest_at(x, z):
        f, e = float(vest_y(z)), min(float(edge_x(z)), 0.62)
        s = min((f + 0.80 - float(front_y(z)) - 0.050) / 0.80, 0.97)
        hw = e / math.sqrt(1 - s * s)
        return Vector((x, f + 0.80 - 0.80 * math.sqrt(max(1 - (x / hw) ** 2, 0.0)), z))

    hem = lambda x: float(np.interp(abs(x), [0, 0.24, 0.56, 0.80], [1.690, 1.525, 1.665, 1.70]))
    ts = [-1, -0.84, -0.67, -0.5, -0.34, -0.17, 0, 0.17, 0.34, 0.5, 0.67, 0.84, 1]
    grid = []
    for k in range(17):
        row = []
        for t in ts:
            low = hem(t * 0.70)
            z = low + (3.38 - low) * k / 16
            row.append(vest_at(t * (min(float(edge_x(z)), 0.62) + 0.075), z))
        grid.append(row)
    lip = [[p + Vector((0, 0.022, -0.016)) for p in grid[0]], [p + Vector((0, 0.080, -0.004)) for p in grid[0]]]
    parts.append(sheet("Vest", lip[::-1] + grid, VEST))

    # ------------------------------------------------------------ lapels and the jacket's collar

    def cloth(x, z, lift):
        """A point on the front of the jacket, lifted off it."""
        q = on(shell_f, x, z)
        e = np.eye(3) * 2e-3
        n = Vector(shell_f(q + e) - shell_f(q - e)).normalized()
        return Vector(q) + n * lift

    lapel_z = [3.130, 3.075, 3.000, 2.920, 2.820, 2.700, 2.580, 2.470, 2.390]
    lapel_x = [0.530, 0.620, 0.700, 0.680, 0.640, 0.580, 0.515, 0.450, 0.402]
    rows = []
    for z, xo in zip(lapel_z, lapel_x):
        xi = float(edge_x(z)) + 0.004
        w = xo - xi
        rows.append([cloth(xi + 0.02, z, -0.050), cloth(xi, z, 0.004), cloth(xi + min(0.02, w * 0.2), z, 0.030),
                     cloth(xi + w * 0.5, z, 0.036), cloth(xo - min(0.02, w * 0.2), z, 0.032), cloth(xo, z, 0.012),
                     cloth(xo - min(0.012, w * 0.1), z, -0.040)])
    both(ds.loft("Lapel", rows, [SUIT] * (len(rows) - 1)))

    front = [cloth(0.366, 3.128, 0.030), cloth(0.370, 3.215, 0.028)]
    tops = front + [Vector(q) for q in ((0.408, -0.335, 3.310), (0.450, -0.135, 3.405), (0.468, 0.085, 3.468), (0.412, 0.325, 3.500),
                                        (0.225, 0.490, 3.508), (0.0, 0.530, 3.508))]
    lows = [(0.505, -0.440, 3.140), (0.655, -0.330, 3.172), (0.690, -0.150, 3.215), (0.700, 0.050, 3.275), (0.650, 0.270, 3.320),
            (0.500, 0.500, 3.310), (0.260, 0.615, 3.290), (0.0, 0.640, 3.280)]
    lows = [Vector(q) for q in shell_f.project(lows, 6)]
    lows[-1].x = 0.0
    flap = []
    for t, b in zip(ds.spline(tops, 3), ds.spline(lows, 3)):
        outward = Vector((t.x + b.x, t.y + b.y - 0.10, 0.75)).normalized()
        m = (t + b) / 2 + outward * 0.045
        flap.append([t - outward * 0.05, t + outward * 0.010, m + outward * 0.012, b + outward * 0.042,
                     b + outward * 0.018 - Vector((0, 0, 0.018)), b - outward * 0.045])
    both(ds.loft("CoatCollar", flap, [SUIT] * (len(flap) - 1), end=None))

    # ------------------------------------------------------------ shirt collar, tie, buttons

    tops = [(0.004, -0.505, 3.400), (0.180, -0.480, 3.425), (0.335, -0.360, 3.460), (0.415, -0.110, 3.510), (0.420, 0.120, 3.545),
            (0.335, 0.340, 3.565), (0.170, 0.445, 3.570), (0.0, 0.470, 3.570)]
    lows = [(0.245, -0.600, 3.160), (0.320, -0.545, 3.225), (0.400, -0.420, 3.300), (0.455, -0.120, 3.380), (0.460, 0.130, 3.420),
            (0.370, 0.375, 3.440), (0.190, 0.485, 3.450), (0.0, 0.510, 3.450)]
    neck = skull_f.project(tops, 6)
    tops = [Vector(p) + (Vector(p) - Vector((0, -0.02, p[2]))).normalized() * 0.020 for p in neck]
    tops[-1].x = 0.0
    flap = []
    for t, b in zip(ds.spline(tops, 3), ds.spline(lows, 3)):
        outward = Vector((t.x + b.x, t.y + b.y, 0.35)).normalized()
        m = (t + b) / 2 + outward * 0.018
        flap.append([t - outward * 0.030, t + outward * 0.016, m + outward * 0.016, b + outward * 0.024,
                     b + outward * 0.004 - Vector((0, 0, 0.014)), b - outward * 0.040])
    both(ds.loft("ShirtCollar", flap, [SHIRT] * (len(flap) - 1), end=None))

    knot = sm.Ellipsoid((0, -0.590, 3.262), (0.168, 0.105, 0.118))
    knot_f = Field(lambda P: smax(knot(P), np.abs(P[:, 0]) - 0.110 - 0.55 * (P[:, 2] - 3.150), 0.05), (-0.24, -0.76, 3.08), (0.24, -0.44, 3.42))
    parts.append(quads("Knot", knot_f, 120, TIE, h=0.018, tries=2))
    rows = []
    for z, w in ((3.190, 0.070), (3.140, 0.098), (3.070, 0.128), (2.990, 0.157), (2.910, 0.180), (2.860, 0.183), (2.800, 0.158),
                 (2.730, 0.112), (2.665, 0.062), (2.615, 0.020)):
        thick = 0.075 * min(1.0, w / 0.10)
        ring = []
        for t, l in ((-1, 0.012), (-0.86, 0.55), (-0.45, 0.92), (0, 1.0), (0.45, 0.92), (0.86, 0.55), (1, 0.012)):
            ring.append(vest_at(t * w, z) + Vector((0, -0.010 - thick * l, 0.0)))
        ring += [vest_at(w * 0.8, z) + Vector((0, 0.02, 0)), vest_at(-w * 0.8, z) + Vector((0, 0.02, 0))]
        rows.append(ring)
    parts.append(ds.loft("Tie", rows[:-1], [TIE] * (len(rows) - 2), start=None, end=vest_at(0, 2.612) + Vector((0, -0.012, 0))))

    for i, z in enumerate((2.462, 2.172, 1.880)):
        c = vest_at(0, z)
        up = (vest_at(0, z + 0.05) - vest_at(0, z - 0.05)).normalized()
        fwd = Vector((1, 0, 0)).cross(up).normalized()
        fwd = fwd if fwd.y < 0 else -fwd
        prof = [(0.100, -0.03), (0.108, 0.012), (0.103, 0.034), (0.088, 0.046), (0.072, 0.036), (0.050, 0.036)]
        parts.append(ds.loft(f"Button{i}", [ds.ellipse_ring(c + fwd * h, (1, 0, 0), up, r, r, 18) for r, h in prof], [GOLD] * 5,
                             start=None, end=c + fwd * 0.039))

    # ------------------------------------------------------------ sleeves, cuffs and hands

    def along(d, r, ry, segs=20):
        return ds.ellipse_ring(s0 + arm_v * d, (0.80, 0, 0.60), (0, 1, 0), r, ry, segs)

    ends = [(0.030 - 0.222 * math.sin(a), 0.222 * math.cos(a)) for a in map(math.radians, (72, 48, 24, 0))]
    tube_ = [(d, r, r * 1.36) for d, r in ends] + [(0.180, 0.230, 0.308), (0.340, 0.234, 0.312), (0.480, 0.240, 0.316), (0.560, 0.244, 0.318),
                                                  (0.660, 0.248, 0.320), (0.820, 0.256, 0.326), (0.980, 0.266, 0.334)]
    hem_ = [(1.070, 0.273, 0.340), (1.105, 0.268, 0.335), (1.115, 0.250, 0.317), (1.060, 0.215, 0.280)]
    both(ds.loft("Sleeve", [along(*r) for r in tube_ + hem_], [SUIT] * (len(tube_) + 3), start=tuple(s0 - arm_v * 0.192), end=None))
    cuff = [(1.040, 0.222, 0.288), (1.110, 0.242, 0.306), (1.165, 0.252, 0.315), (1.195, 0.247, 0.310), (1.203, 0.228, 0.290), (1.150, 0.180, 0.240)]
    both(ds.loft("Cuff", [along(*r) for r in cuff], [SHIRT] * 5, start=None, end=None))

    wrist = s0 + arm_v * 1.13
    limb = [(sm.Cone(s0 + arm_v * 1.06, wrist, 0.185, 0.196, flat=1.30), 0.0),
            (sm.Cone(wrist + arm_v * 0.03, (1.550, 0.215, 1.885), 0.196, 0.236, flat=1.36), 0.05),
            (sm.Ellipsoid((1.640, 0.235, 1.760), (0.262, 0.352, 0.290), axis=(0.35, 0, -0.94), side=(0.94, 0, 0.35)), 0.07)]
    fingers = [((1.650, 0.000, 1.660), (1.636, 0.000, 1.395), 0.104, 0.100), ((1.720, 0.185, 1.660), (1.700, 0.188, 1.362), 0.104, 0.100),
               ((1.770, 0.368, 1.660), (1.750, 0.372, 1.400), 0.100, 0.096), ((1.795, 0.525, 1.690), (1.785, 0.530, 1.494), 0.090, 0.086)]
    thumb = [sm.Cone((1.465, 0.050, 1.855), (1.340, -0.075, 1.730), 0.132, 0.118), sm.Cone((1.340, -0.075, 1.730), (1.312, -0.110, 1.590), 0.118, 0.108)]

    def hand_fn(P):
        d = None
        for shape, k in limb:
            d = shape(P) if d is None else smin(d, shape(P), max(k, 1e-3))
        f = np.full(len(P), 10.0)
        for a, b, ra, rb in fingers:
            f = smin(f, sm.Cone(a, b, ra, rb)(P), 0.004)
        return smin(smin(d, f, 0.030), smin(thumb[0](P), thumb[1](P), 0.03), 0.045)

    hand = quads("Hand", Field(hand_fn, (1.10, -0.26, 1.22), (2.00, 0.70, 2.36), sym=False), 720, SKIN, h=0.018, tries=5)
    cull(hand, (Field(lambda P: (P - s0) @ arm_v - 1.155, *nowhere, sym=False), 0.0))
    both(hand)

    # ------------------------------------------------------------ trousers and shoes

    hips = stack([(1.200, 0, 0.780, -0.480, 0.520), (1.300, 0, 0.885, -0.660, 0.620), (1.400, 0, 0.938, -0.790, 0.700),
                  (1.500, 0, 0.968, -0.885, 0.770), (1.600, 0, 0.980, -0.945, 0.810), (1.760, 0, 0.980, -0.985, 0.830)], p=2.1, k=0.06)
    leg = stack([(0.290, 0.436, 0.318, -0.290, 0.425), (0.450, 0.434, 0.320, -0.300, 0.425), (0.650, 0.431, 0.326, -0.325, 0.425),
                 (0.850, 0.433, 0.346, -0.375, 0.435), (1.000, 0.437, 0.366, -0.430, 0.460), (1.150, 0.446, 0.392, -0.490, 0.510),
                 (1.350, 0.450, 0.430, -0.560, 0.580)], p=2.5, k=0.03)
    hem_z = lambda y: 0.300 + 0.085 * (0.425 - y) / 0.72                  # higher over the shoe, lower at the heel
    trousers_f = Field(lambda P: smax(smin(hips(P), leg(P), 0.025), hem_z(P[:, 1]) + 0.025 - P[:, 2], 0.012), (-1.08, -1.08, 0.22), (1.08, 0.94, 1.80))
    trousers = quads("Trousers", trousers_f, 900, SUIT, h=0.028)
    rows = []
    for k, h in ((0.915, 0.082), (1.022, 0.070), (1.026, 0.008), (1.008, -0.014), (0.900, -0.004)):
        ring = []
        for i in range(28):
            a = 2 * math.pi * i / 28
            ca, sa = math.cos(a), math.sin(a)
            r = (abs(ca) ** 2.5 + abs(sa) ** 2.5) ** (-1 / 2.5) * k
            y = 0.066 + r * sa * 0.361
            ring.append(Vector((0.4355 + r * ca * 0.3195, y, hem_z(y) + h)))
        rows.append(ring)
    both(ds.loft("Hem", rows, [SUIT] * 4, start=None, end=None))

    turn = math.radians(20)
    toe, side = np.array((math.sin(turn), -math.cos(turn), 0)), np.array((math.cos(turn), math.sin(turn), 0))
    centre, half_l, half_w = np.array((0.548, -0.075, 0.0)), 0.590, 0.405

    def shoe_fn(P):
        q = P - centre
        l, w, z = q @ toe / half_l, q @ side / half_w, P[:, 2] - 0.10
        up_, down = np.maximum(z, 0) / 0.325, np.maximum(-z, 0) / 0.30
        r = np.maximum((np.abs(l) ** 2.4 + np.abs(w) ** 2.5 + up_ ** 2.15 + down ** 2.4) ** (1 / 2.3), 1e-3)
        rad = np.maximum(np.linalg.norm(np.stack([l * half_l, w * half_w, z]), axis=0), 1e-3)
        return smax(rad * (1 - 1 / r), -P[:, 2], 0.045)

    shoe_f = Field(shoe_fn, (0.00, -0.76, -0.06), (1.12, 0.60, 0.50), sym=False)
    shoe = quads("Shoe", shoe_f, 260, SHOE, h=0.022)

    def sole_ring(k, z, segs=28):
        out_ = []
        for i in range(segs):
            a = 2 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            r = (abs(ca) ** 2.4 + abs(sa) ** 2.5) ** (-1 / 2.45) * k
            out_.append(Vector(centre + toe * (r * ca * half_l) + side * (r * sa * half_w) + np.array((0, 0, z))))
        return out_

    both(ds.loft("Sole", [sole_ring(*r) for r in ((0.985, 0.0), (1.022, 0.016), (1.030, 0.068), (1.012, 0.086), (0.940, 0.090))],
                 [SHOE] * 4, end=None))

    # ------------------------------------------------------------ hide what is buried, then one mesh

    cull(head, (Field(lambda P: np.maximum(0.24 - P[:, 1], 4.80 - P[:, 2]), *nowhere), 0.0), (grey_f, 0.03), (coat_f, 0.10))
    side_f = sm.Ellipsoid((0, 0.250, 4.180), (9.0, 0.470, 0.480))
    cull(grey, (Field(lambda P: np.maximum(-side_f(P), 0.36 - P[:, 1]), *nowhere), 0.10), (skull_f, 0.02))
    for o in parts:
        if o.name.startswith("Hair"):
            cull(o, (skull_f, 0.05), (grey_f, 0.05))
    cull(trousers, (coat_f, 0.05), (shoe_f, 0.03), (Field(lambda P: P[:, 2] - hem_z(P[:, 1]) - 0.029, *nowhere), 0.0))
    cull(shoe, (Field(leg, *nowhere), 0.04), (Field(lambda P: P[:, 2] - 0.086, *nowhere), 0.0))
    parts.extend((head, grey, trousers))
    both(shoe)

    # how far the arm stays from the jacket, by how far it is turned in from the A-pose
    co = np.concatenate([sm._get_co(o) for o in parts if o.name in ("Hand", "Sleeve", "Cuff")]) - s0
    co = co[co @ arm_v > 0.55]
    for t in range(0, 30, 4):
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
        q = np.stack([co[:, 0] * c + co[:, 2] * s, co[:, 1], co[:, 2] * c - co[:, 0] * s], 1) + s0
        print(f"[make] arm {37 - t} degrees out: {min(coat_f(q).min(), trousers_f(q).min()):.3f} studs clear")

    for o in parts:
        print(f"[make] {o.name}: {ds.tris(o)} triangles")
    mats = materials(ds)
    for o in parts:                              # joining keeps each face's slot only if every part has the slots
        ds.set_materials(o, mats)
    man = ds.join(parts, "Manager")
    ds.smooth(man, 50)

    def detail(face):
        """Texture space by what players look at: the face most, the soles least."""
        c, m = face.center, face.material_index
        if m == SKIN and c.z > 3.3 and c.y < 0.1:
            return 1.8
        if m == SKIN and c.z < 1.90 and abs(c.x) < 1.47 and c.y < 0.06:
            return 0.95                          # the thumb: a patch of its own, or it lands on the fingers in the texture
        if m == VEST and abs(c.x) < 0.42 and c.z > 2.5:
            return 1.9                           # the painted shirt front, for a clean edge
        if m == LINE:
            return 1.5                           # apart from the lid, so the line's edge is a clean cut in the texture
        if m in (WHITE, PUPIL, LID, GOLD, NOSE, TIE, SHIRT, BROW):
            return 1.4
        if m == SUIT and c.z < 1.45 and abs(c.x) < 0.45 and face.normal.x * c.x < -0.25 * abs(c.x):
            return 0.92                          # the inside of the legs: it landed on the back of the shin
        if c.z < 0.06 and face.normal.z < -0.8:
            return 0.25
        return 0.9

    ds.unwrap_weighted(man, detail, size=TEX_SIZE)
    return man


def materials(ds):
    """Flat colours with a soft painted shadow where shapes meet, in slot order."""
    def shaded(g, color, rough, shade, reach=0.16, keep=None):
        ao = g.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 16
        ao.inputs["Distance"].default_value = reach
        dark = g.ramp(ao.outputs["AO"], [(0.0, "#ffffff"), (0.04, "#ffffff"), (0.14, shade), (1.0, "#ffffff")])
        if keep is not None:
            dark = g.mix("#ffffff", dark, keep)
        return g.finish(g.mix(color, dark, 1.0, "MULTIPLY"), rough)

    def flat(name, color, rough, shade, reach=0.16):
        return shaded(ds.Graph(name), color, rough, shade, reach)

    # the shirt front is painted on the waistcoat: a V down to the tie's tip
    vest = ds.Graph("Vest")
    side = vest.math("ABSOLUTE", vest.x)
    low = vest.maprange(vest.z, 2.600, 2.870, 0.0, 0.200, clamp=False)
    high = vest.maprange(vest.z, 2.870, 3.200, 0.200, 0.315, clamp=False)
    line = vest.mixf(low, high, vest.math("GREATER_THAN", vest.z, 2.870))
    shirt = vest.maprange(vest.math("SUBTRACT", line, side), -0.003, 0.003)
    shaded(vest, vest.mix("#5a103f", "#f4ebe4", shirt), 0.85, "#8d7a88")

    # hardly any shadow between arm and jacket: it would stay behind as a smudge when he lifts the arm
    suit = ds.Graph("Suit")
    beside = suit.math("MULTIPLY", suit.maprange(suit.math("ABSOLUTE", suit.x), 0.52, 0.68),
                       suit.math("MULTIPLY", suit.maprange(suit.z, 1.62, 1.76), suit.maprange(suit.z, 3.00, 2.84)))
    shaded(suit, "#a01070", 0.85, "#a8708f", keep=suit.math("SUBTRACT", 1.0, suit.math("MULTIPLY", beside, 0.92)))

    return [flat("Skin", "#ffc48a", 0.85, "#eab088", 0.11), flat("Nose", "#ffb67c", 0.85, "#eca880", 0.11), flat("Lid", "#f8a86e", 0.85, "#e6a078", 0.11),
            flat("White", "#fdfbf6", 0.35, "#d8cfd0", 0.08), flat("Pupil", "#4a2216", 0.4, "#ffffff", 0.02), flat("Line", "#2a1712", 0.85, "#ffffff", 0.02),
            flat("Hair", "#4a2e26", 0.70, "#8a6a62"), flat("Grey", "#86716b", 0.85, "#8f7f7c"), suit.mat,
            vest.mat, flat("Shirt", "#f6eee8", 0.85, "#c9b8bb"), flat("Tie", "#fdb414", 0.6, "#d08a3c"), flat("Gold", "#fdc022", 0.35, "#d08a3c"),
            flat("Shoe", "#261b18", 0.35, "#8a8a90"), flat("Brow", "#4a2e26", 0.80, "#ffffff", 0.02)]
