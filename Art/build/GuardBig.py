"""The big, burly bank guard: 6 studs to the top of the cap and 5 wide, facing -Y, in the reference's A-pose.

    py -3 Art/kit/make.py GuardBig [--bake]

Measured from Vault/Reference Images/characters/guard_burly.png (front and side view, 109 pixels a stud). Built like the
round guard: soft shapes are distance fields turned into even quads (kit/human.py), hard ones are lofts. Everything is
one mesh, mirrored exactly left to right.
"""
import math

TEX_SIZE = 1024
PREVIEW_RES = (1000, 1100)

(SKIN, SHIRT, COLLAR, TROUSERS, CAP, BLACK, SHOE, HAIR, NOSE, WHITE, PUPIL, GOLD, BUCKLE, LINE, MOUTH) = range(15)

ARM = (0.335, 0.0, -0.9422)                      # 20 degrees out from straight down
CUFF = (0.530, 0.0, -0.848)                      # the sleeve's hem faces further out than the arm hangs
SHOULDER = (1.50, 0.38, 3.62)
WRIST = (2.01, 0.41, 2.15)
BELT = 1.995                                     # the belt's middle height


def frown(x):
    """The height of the mouth line across the face."""
    return 4.632 - 0.133 * (abs(x) / 0.42) ** 2.1


# ---------------------------------------------------------------- the R15 rig (kit/rig15.py), in the A-pose above

ELBOW = tuple(s + a * 0.94 for s, a in zip(SHOULDER, ARM))
RIG = {
    "joints": {"LowerTorso": (0, 0.0, 1.92), "UpperTorso": (0, 0.0, 2.15), "Head": (0, 0.25, 4.32),
               "UpperArm": SHOULDER, "LowerArm": ELBOW, "Hand": WRIST,
               "UpperLeg": (0.420, 0.0, 1.52), "LowerLeg": (0.500, 0.02, 1.00), "Foot": (0.555, 0.06, 0.48)},
    "arm_turn": 4,
    "points": {"HatAttachment": ("Head", (0, 0.03, 5.92)), "GripAttachment": ("Hand", (2.06, 0.25, 1.62)),
               "ShoulderAttachment": ("UpperArm", (1.60, 0.38, 4.27))},
    "root": {"size": [2.0, 2.0, 1.0], "centre": [0, 3.02, 0]},              # Roblox studs, HumanoidRootPart
}


def rig_weights(co, shell, tris):
    """Which bones move each vertex, by the piece it belongs to, and which parts that piece may be cut into."""
    import numpy as np

    names = ["LowerTorso", "UpperTorso", "Head", "UpperArm", "LowerArm", "Hand", "UpperLeg", "LowerLeg", "Foot"]
    ix = {n: i for i, n in enumerate(names)}
    W, own = np.zeros((len(co), len(names))), np.zeros((len(co), len(names)))
    P = np.abs(co * [1, 0, 0]) + co * [0, 1, 1]  # the +X half
    arm, shoulder = np.array(ARM), np.array(SHOULDER)
    ramp = lambda v, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
    along = (P - shoulder) @ arm
    found = {}

    for s in range(shell.max() + 1):
        v = np.where(shell == s)[0]
        p, lo, hi = P[v], P[v].min(0), P[v].max(0)

        def put(**weights):
            for n, w in weights.items():
                W[v, ix[n]] = w
                own[v, ix[n]] = 1

        if hi[2] > 4.55 and (lo[2] + hi[2]) / 2 > 4.40:
            kind = "head"
            put(Head=1)
        elif hi[2] < 0.75:
            kind = "shoe"
            put(Foot=1)
        elif lo[0] > 0.80 and lo[2] < 2.0:
            kind = "arm"
            fore, hand = ramp(along[v], 0.74, 1.14), ramp(along[v], 1.44, 1.68)
            put(UpperArm=1 - fore, LowerArm=fore * (1 - hand), Hand=hand)
        elif lo[0] > 0.60:
            kind = "sleeve"
            put(UpperArm=1)
        elif lo[2] > 1.60 and hi[2] < 2.30:
            kind = "belt"
            put(LowerTorso=1)
        elif hi[2] < 2.30:
            kind = "trousers"
            far = np.hypot((p[:, 0] - 0.43) / 0.36, (p[:, 1] - 0.0) / 0.46)
            leg = (1 - ramp(p[:, 2], 1.34, 1.72)) * (1 - ramp(far, 1.05, 1.45))
            shin = 1 - ramp(p[:, 2], 0.82, 1.18)
            put(LowerTorso=1 - leg, UpperLeg=leg * (1 - shin), LowerLeg=leg * shin)
        elif lo[2] > 3.40:
            kind = "collar"
            put(UpperTorso=1)
        else:
            kind = "shirt"
            put(UpperTorso=1)
            low = 1 - ramp(p[:, 2], 2.16, 2.60)  # tucked into the belt
            low *= 0.95                          # never all of it: every face must belong to a part of the shirt
            W[v] *= (1 - low)[:, None]
            W[v, ix["LowerTorso"]] += low
        found[kind] = found.get(kind, 0) + 1
    print("[rig15] pieces:", found)
    return names, W, own


def build(out_dir):
    import bpy
    import numpy as np
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree

    import dsart as ds
    import human as hu
    import sdfmesh as sm
    from human import Field, cull, mirrored, pchip, quads, smax, smin, stack

    nowhere = ((0, 0, 0), (0, 0, 0))             # a field that is only asked, never meshed, needs no box
    parts = []

    def both(obj):
        parts.extend((obj, mirrored(obj)))

    # ------------------------------------------------------------ head: a narrow brow over a huge jaw, on a bull neck

    upper = stack([(4.120, 0, 0.638, -0.480, 0.100), (4.300, 0, 0.632, -0.580, 0.190), (4.500, 0, 0.614, -0.685, 0.270),
                   (4.620, 0, 0.594, -0.705, 0.380), (4.720, 0, 0.566, -0.655, 0.480), (4.800, 0, 0.539, -0.590, 0.550), (4.900, 0, 0.503, -0.535, 0.585),
                   (5.000, 0, 0.478, -0.507, 0.580), (5.100, 0, 0.460, -0.493, 0.570), (5.200, 0, 0.446, -0.480, 0.560),
                   (5.300, 0, 0.430, -0.455, 0.540), (5.450, 0, 0.390, -0.360, 0.500), (5.600, 0, 0.330, -0.220, 0.420)],
                  p=2.08)
    lip = sm.Ellipsoid((0, -0.610, 4.675), (0.330, 0.155, 0.078))
    column = stack([(3.800, 0, 0.650, -1.040, 0.190), (4.100, 0, 0.652, -1.035, 0.190), (4.200, 0, 0.652, -1.018, 0.190),
                    (4.300, 0, 0.647, -0.985, 0.190), (4.400, 0, 0.638, -0.950, 0.190), (4.500, 0, 0.624, -0.912, 0.185),
                    (4.600, 0, 0.603, -0.868, 0.180), (4.700, 0, 0.575, -0.815, 0.170), (4.850, 0, 0.525, -0.720, 0.150)],
                   p=2.35)
    neck = stack([(3.600, 0, 0.620, -0.300, 0.760), (4.200, 0, 0.622, -0.250, 0.735), (4.450, 0, 0.612, -0.200, 0.700),
                  (4.600, 0, 0.585, -0.200, 0.655), (4.800, 0, 0.530, -0.200, 0.590)], p=2.2)

    def jaw(P):
        x, y, z = P.T
        floor = 4.038 - z                        # level under the chin, rising to the ear behind it
        rise = ((y + 0.380) * 0.447 - (z - 4.045) * 0.894)
        d = smax(column(P), smax(floor, rise, 0.10), 0.20)
        top = 4.632 - 0.133 * (np.minimum(np.abs(x), 0.60) / 0.42) ** 2.1
        # beside the mouth the chin draws back into the cheek; its lower corners stay as they are
        t = np.clip((np.abs(x) - 0.06) / 0.40, 0, 1)
        h = np.clip((z - 4.24) / 0.30, 0, 1)
        return smax(d + 0.22 * t * t * (3 - 2 * t) * h * h * (3 - 2 * h), (z - top) * 0.92, 0.085)

    tip = math.radians(21)                       # the cap is built level and tipped back
    up, fwd = Vector((0, math.sin(tip), math.cos(tip))), Vector((0, -math.cos(tip), math.sin(tip)))
    mid = Vector((0, 0.137, 5.390))              # the middle of the top of its band
    cap_h = lambda P: (P - np.array(mid)) @ np.array(up)
    cap_r = lambda P: np.hypot(P[:, 0], (P - np.array(mid)) @ np.array(fwd))

    def skull(P):
        face = smin(upper(P), lip(P), 0.07)
        # the chin's ledge under the mouth runs out in the cheeks
        fade = np.clip((np.abs(P[:, 0]) - 0.14) / 0.32, 0, 1) * np.clip((-0.20 - P[:, 1]) / 0.25, 0, 1)
        fade *= np.clip((0.62 - np.abs(P[:, 0])) / 0.14, 0, 1)       # but not on the outline of the jaw: it would bulge
        d = smin(smin(face, jaw(P), 0.030 + 0.260 * fade * fade), neck(P), 0.035)
        return smax(d, cap_h(P) + 0.05, 0.04)    # it ends inside the cap

    skull_f = Field(skull, (-0.80, -1.12, 3.90), (0.80, 0.85, 5.68))
    head = quads("Head", skull_f, 1700, SKIN, h=0.024)

    def on_face(x, z):
        """Where the head is, straight behind a point of the front view."""
        ys = np.linspace(-1.2, 0.3, 3001)
        inside = skull_f(np.stack([np.full(3001, x), ys, np.full(3001, z)], 1)) < 0
        return np.array([x, ys[np.argmax(inside)], z])

    ear = sm.Ellipsoid((0.602, 0.280, 4.800), (0.132, 0.194, 0.231), axis=(0.08, 0.04, 1), side=(1, -0.30, 0))
    dish = sm.Ellipsoid((0.742, 0.243, 4.822), (0.072, 0.124, 0.148), axis=(0.08, 0.04, 1), side=(1, -0.30, 0))
    ear_f = Field(lambda P: smax(ear(P), -dish(P), 0.060), (0.38, 0.04, 4.52), (0.82, 0.54, 5.08), sym=False)
    both(cull(quads("Ear", ear_f, 210, SKIN, h=0.017, tries=2), (skull_f, 0.03)))

    # ------------------------------------------------------------ hair: short sideburns, down to the neck behind

    locks = stack([(4.400, 0, 0.480, -0.300, 0.655), (4.520, 0, 0.525, -0.300, 0.682), (4.650, 0, 0.549, -0.300, 0.692),
                   (4.750, 0, 0.555, -0.300, 0.684), (4.850, 0, 0.557, -0.300, 0.668), (4.950, 0, 0.557, -0.300, 0.647),
                   (5.050, 0, 0.555, -0.300, 0.617), (5.150, 0, 0.550, -0.300, 0.595), (5.300, 0, 0.525, -0.300, 0.560),
                   (5.450, 0, 0.470, -0.300, 0.510), (5.600, 0, 0.400, -0.300, 0.430)], p=2.35)
    nape = pchip([-0.30, 0.095, 0.30, 0.42, 0.50, 0.60, 0.80], [4.845, 4.835, 4.790, 4.685, 4.590, 4.535, 4.520])

    def hair_fn(P):
        y, z = P[:, 1], P[:, 2]
        line = -0.052 - 0.036 / (1 + np.exp((5.045 - z) / 0.014))    # the hairline steps forward over the sideburn
        d = smin(locks(P), skull(P) - 0.045, 0.03)
        # it tucks in under the band of the cap instead of poking through it
        d = smax(d, cap_r(P) - 0.536 - 0.7 * np.maximum(-0.155 - cap_h(P), 0), 0.02)
        return smax(smax(d, line - y, 0.040), nape(y) - z, 0.060)

    hair_f = Field(hair_fn, (-0.70, -0.16, 4.42), (0.70, 0.80, 5.70))
    hair = quads("Hair", hair_f, 820, HAIR, h=0.019)

    # ------------------------------------------------------------ face

    nose = sm.Ellipsoid((0, -0.690, 4.815), (0.168, 0.168, 0.129))
    parts.append(cull(hu.ellipsoid_mesh(ds, "Nose", nose.c, nose.r, 18, 9, NOSE, axis="y"), (skull_f, 0.02)))

    # the eyes are shallow lenses that lean with the face; e_x, e_f, e_u: across, forward and up
    out, lean = math.radians(25), math.radians(8)
    e_x = Vector((math.cos(out), math.sin(out), 0))
    e_f = Vector((math.sin(out) * math.cos(lean), -math.cos(out) * math.cos(lean), math.sin(lean)))
    e_u = e_f.cross(e_x)
    eye_r = (0.146, 0.050, 0.131)
    eye_c = Vector(on_face(0.205, 4.992)) - e_f * 0.006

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

    # the eyelid cuts the eye off level under the brow; its edge is a painted band, not a ledge
    lid_edge = math.radians(66)
    stops = [(lid_edge, -0.004), (lid_edge, 0.009), (lid_edge - math.radians(4), 0.012)]
    stops += [(lid_edge * k, 0.012) for k in (0.76, 0.56, 0.36, 0.18)]
    both(cull(ball("Lid", (0, 0, 1), stops, [LINE, LINE] + [SKIN] * 4, 22, 0.012), (skull_f, 0.02)))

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

    both(dot("Pupil", 0.155, 5.002, 0.062, 0.007, PUPIL, 16))

    # thick slanted brows, low enough at the nose to cover the corner of the eye
    def brow_y(x, z):
        return min(on_face(x, z)[1], (eye_c.y - eye_r[1] - 0.012) if 0.09 < x < 0.31 and z < 5.11 else 9.0)

    brow_line = [(0.056, 5.050, 0.044), (0.150, 5.104, 0.051), (0.245, 5.153, 0.056), (0.340, 5.200, 0.057)]
    brow_pts = [np.array([x, brow_y(x, z) - 0.006, z]) for x, z, _ in brow_line]
    path = ds.spline(brow_pts, 3)
    rr = np.interp(np.linspace(0, 3, len(path)), range(4), [b[2] for b in brow_line])
    ends = lambda i: 0.93 if i in (0, len(path) - 1) else 1.0
    both(ds.sweep("Brow", path, lambda p: (0, -1, 0.2),
                  lambda i: [(a * 0.72 * rr[i] * ends(i), b * rr[i] * ends(i)) for a, b in ds.circle_profile(1, 8)],
                  [HAIR] * (len(path) - 1), start=path[0] + (path[0] - path[1]).normalized() * 0.010,
                  end=path[-1] + (path[-1] - path[-2]).normalized() * 0.010))

    # the frown is a thin shape in the fold over the chin, not paint, which breaks up in Roblox a few studs away
    def out_of_face(p):
        e = np.eye(3) * 0.012
        return Vector(skull_f(np.array(p) + e) - skull_f(np.array(p) - e)).normalized()

    tree = BVHTree.FromObject(head, bpy.context.evaluated_depsgraph_get())
    xs = np.linspace(-0.415, 0.415, 27)
    depth = [tree.ray_cast(Vector((x, -2.0, frown(x) + 0.010)), Vector((0, 1, 0)))[0].y for x in xs]
    soft = np.convolve(np.pad(depth, 2, mode="reflect", reflect_type="odd"), [0.1, 0.2, 0.4, 0.2, 0.1], "valid")
    mouth = [Vector((x, min(a, b), frown(x) + 0.010)) for x, a, b in zip(xs, depth, soft)]
    wide = np.interp(np.abs(xs), [0, 0.20, 0.34, 0.415], [0.0170, 0.0165, 0.0125, 0.0070])
    parts.append(ds.sweep("Mouth", mouth, [out_of_face(q) for q in mouth],
                          lambda i: [(a * 0.019 - 0.004, b * wide[i]) for a, b in ds.circle_profile(1, 6)],
                          [MOUTH] * (len(mouth) - 1), start=mouth[0] + (mouth[0] - mouth[1]).normalized() * 0.008,
                          end=mouth[-1] + (mouth[-1] - mouth[-2]).normalized() * 0.008))

    # ------------------------------------------------------------ cap

    def cap_ring(rx, rf, h, shift=0.0, segs=42):
        """h: height over the top of the band; shift: how far the ring sits forward."""
        return [mid + Vector((rx * math.sin(2 * math.pi * i / segs), 0, 0))
                + fwd * (shift + rf * math.cos(2 * math.pi * i / segs)) + up * h for i in range(segs)]

    crown = [(0.500, 0.500, -0.012, 0.0), (0.565, 0.552, 0.028, 0.0), (0.622, 0.604, 0.095, 0.024),
             (0.650, 0.632, 0.160, 0.043), (0.661, 0.645, 0.228, 0.058), (0.651, 0.638, 0.286, 0.069),
             (0.614, 0.606, 0.336, 0.085), (0.525, 0.540, 0.380, 0.112), (0.380, 0.400, 0.418, 0.170), (0.195, 0.205, 0.440, 0.240)]
    parts.append(ds.loft("Crown", [cap_ring(rx, rf, h, s) for rx, rf, h, s in crown], [CAP] * (len(crown) - 1), start=None,
                         end=mid + fwd * 0.290 + up * 0.447))
    band = [(0.505, 0.016), (0.541, -0.008), (0.560, -0.148), (0.544, -0.166), (0.380, -0.152)]
    parts.append(ds.loft("Band", [cap_ring(r, r * 0.985, h) for r, h in band], [BLACK] * 4, start=None, end=None))

    visor = []
    for i in range(19):
        a = math.radians(-88 + 176 * i / 18)
        ca, sa = max(0.0, math.cos(a)), math.sin(a)
        at = mid + Vector((0.548 * sa, 0, 0)) + fwd * (0.538 * ca) + up * (-0.140 - 0.042 * ca)
        edge = Vector((math.copysign(0.580 * abs(sa) ** 0.95 - 0.030 * abs(sa) ** 10, sa), 0.020 - 0.875 * ca ** 1.12,
                       5.238 + 0.080 * ca * ca))
        prof = [(0.0, 0.028), (0.45, 0.042), (0.82, 0.050), (0.94, 0.036), (0.99, 0.004), (0.96, -0.030), (0.84, -0.050),
                (0.45, -0.040), (0.0, -0.026)]
        visor.append([at.lerp(edge, t) + Vector((0, -0.25, 0.97)) * (e * (0.35 + 0.65 * ca ** 0.5) + 0.030 * ca * math.sin(math.pi * t))
                      for t, e in prof])
    parts.append(ds.loft("Visor", visor, [BLACK] * 18))

    shield = [(0, 5.905), (0.048, 5.868), (0.108, 5.846), (0.163, 5.850), (0.187, 5.820), (0.187, 5.705), (0.166, 5.620),
              (0.115, 5.552), (0.055, 5.516), (0, 5.504)]
    shield = shield + [(-x, z) for x, z in shield[-2:0:-1]]
    face_y = pchip([5.46, 5.55, 5.65, 5.75, 5.86, 5.93], [-0.446, -0.487, -0.511, -0.515, -0.486, -0.445])

    def shield_ring(k, lift):
        return [Vector((x * k, float(face_y(5.70 + (z - 5.70) * k)) + 1.3 * (x * k) ** 2 - lift, 5.70 + (z - 5.70) * k))
                for x, z in shield]

    parts.append(ds.loft("Badge", [shield_ring(1.0, -0.13), shield_ring(1.0, 0.0), shield_ring(0.93, 0.018),
                                   shield_ring(0.55, 0.026)], [GOLD] * 3, start=None))

    # ------------------------------------------------------------ shirt: a barrel chest on a narrow waist

    torso = stack([(1.960, 0, 0.740, -0.775, 0.750), (2.150, 0, 0.792, -0.835, 0.800), (2.250, 0, 0.860, -0.925, 0.855),
                   (2.350, 0, 0.930, -1.005, 0.910), (2.450, 0, 1.000, -1.080, 0.965), (2.550, 0, 1.070, -1.140, 1.015),
                   (2.700, 0, 1.160, -1.210, 1.095), (2.850, 0, 1.240, -1.270, 1.170), (3.000, 0, 1.305, -1.298, 1.240),
                   (3.150, 0, 1.352, -1.300, 1.300), (3.300, 0, 1.385, -1.272, 1.338), (3.450, 0, 1.405, -1.210, 1.355),
                   (3.550, 0, 1.408, -1.150, 1.355), (3.650, 0, 1.400, -1.070, 1.346), (3.750, 0, 1.375, -0.975, 1.327),
                   (3.850, 0, 1.330, -0.868, 1.300), (3.950, 0, 1.260, -0.745, 1.258), (4.050, 0, 1.160, -0.600, 1.200),
                   (4.150, 0, 1.020, -0.440, 1.122), (4.250, 0, 0.840, -0.270, 1.020), (4.350, 0, 0.600, -0.080, 0.900)],
                  p=2.25)
    s0, arm_v, cuff_v = np.array(SHOULDER), np.array(ARM), np.array(CUFF)
    yoke = sm.Cone((0.500, 0.400, 3.735), (1.330, 0.385, 3.648), 0.610, 0.636, flat=1.18, side=(0, 0, 1))

    shirt_f = Field(lambda P: smin(torso(P), yoke(P), 0.16), (-2.20, -1.42, 1.88), (2.20, 1.46, 4.46))
    shirt = quads("Shirt", shirt_f, 1150, SHIRT, h=0.042)

    # each sleeve is a closed piece round the shoulder: a ball that keeps its shape when he lifts the arm, then a cuff
    ball_r, wide_y = 0.645, 1.195
    rows = [(-ball_r * math.cos(a), ball_r * math.sin(a)) for a in map(math.radians, (11, 23, 36, 49, 62, 76))]
    rows += [(0.0, 0.646), (0.13, 0.649), (0.25, 0.648), (0.345, 0.640)]
    rows += [(0.352, 0.655), (0.385, 0.680), (0.490, 0.684), (0.595, 0.666), (0.642, 0.640), (0.640, 0.600), (0.590, 0.500)]
    sleeve = []
    for t, r in rows:
        k = float(np.clip((t + 0.10) / 0.45, 0, 1))                  # from square to the arm to the slant of the hem
        across = Vector(arm_v * (1 - k) + cuff_v * k).normalized()
        across = Vector((-across.z, 0, across.x))
        sleeve.append(ds.ellipse_ring(s0 + arm_v * t, across, (0, 1, 0), r, r * (wide_y - 0.09 * k), 24))
    both(ds.loft("Sleeve", sleeve, [COLLAR] * (len(rows) - 1), start=tuple(s0 - arm_v * ball_r), end=None))

    # the collar lies on the shirt: its lower edge follows the cloth, its upper edge the neck
    neck_f = Field(lambda P: np.minimum(neck(P), shirt_f(P)), *nowhere)
    top_edge = [(0.250, -0.640, 4.000), (0.460, -0.420, 4.080), (0.610, -0.080, 4.215), (0.665, 0.150, 4.330),
                (0.655, 0.400, 4.405), (0.560, 0.640, 4.445), (0.320, 0.790, 4.460), (0.0, 0.830, 4.460)]
    low_edge = [(0.235, -0.800, 3.925), (0.590, -0.850, 3.685), (0.775, -0.450, 3.900), (0.860, -0.080, 4.105),
                (0.885, 0.250, 4.230), (0.825, 0.600, 4.285), (0.500, 0.920, 4.200), (0.0, 1.030, 4.165)]

    def lay(points, field, lift):
        q = field.project(points, 8)
        eps = 1e-3
        n = np.stack([(field(q + e) - field(q - e)) / (2 * eps) for e in np.eye(3) * eps], axis=1)
        q = q + n / np.linalg.norm(n, axis=1)[:, None] * lift
        q[-1, 0] = 0.0
        return [Vector(p) for p in q]

    def cloth(p):
        e = np.eye(3) * 1e-3
        return Vector(shirt_f(np.array(p) + e) - shirt_f(np.array(p) - e)).normalized()

    cut = lambda pts: ds.spline(pts[:2], 3)[:-1] + ds.spline(pts[1:], 3)     # a sharp corner at the collar's point
    stand = lay(top_edge[:2] + top_edge[-1:], neck_f, 0.030)[:2] + [Vector(p) for p in top_edge[2:]]
    tops, lows = cut(stand), cut(lay(low_edge, shirt_f, 0.010))
    flap = []
    for t, b in zip(tops, lows):
        outward = Vector((t.x + b.x, t.y + b.y - 0.40, 0.75)).normalized()
        m = (t + b) / 2 + outward * 0.040
        m += cloth(m) * max(0.0, 0.045 - float(shirt_f([m])[0]))     # never under the cloth
        inward = (Vector((0, 0.20, 0)) - Vector((t.x, t.y, 0))).normalized()
        n, down = cloth(b), (b - t).normalized()
        flap.append([t + inward * 0.150 - Vector((0, 0, 0.030)), t + inward * 0.030 + Vector((0, 0, 0.008)), t + outward * 0.022,
                     m, b + n * 0.034, b + n * 0.018 + down * 0.012, b - n * 0.040])
    both(ds.loft("Collar", flap, [COLLAR] * (len(flap) - 1), end=None))

    # ------------------------------------------------------------ belt: slanted edges, so no thin ledge can flicker

    def belt_ring(h, hw, front, back, segs=36):
        c, hd, ring = (front + back) / 2, (back - front) / 2, []
        for i in range(segs):
            a = 2 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            r = (abs(ca) ** 2.25 + abs(sa) ** 2.25) ** (-1 / 2.25)
            ring.append(Vector((r * ca * hw, c + r * sa * hd, BELT + h)))
        return ring

    belt = [(0.142, 0.752, -0.790, 0.755), (0.108, 0.812, -0.850, 0.815), (0.000, 0.790, -0.826, 0.793),
            (-0.108, 0.757, -0.792, 0.762), (-0.142, 0.700, -0.730, 0.705)]
    parts.append(ds.loft("Belt", [belt_ring(*r) for r in belt], [BLACK] * 4, start=None, end=None))
    parts.append(ds.block("Buckle", (0, -0.838, 1.957), (0.555, 0.100, 0.315), 0.022, mat=BUCKLE,
                          axes=((1, 0, 0), (0, 0.980, 0.199), (0, -0.199, 0.980))))

    # ------------------------------------------------------------ trousers: narrow hips on two sturdy legs

    bowl = sm.Ellipsoid((0, -0.035, 1.970), (0.725, 0.745, 0.545))
    leg = stack([(0.375, 0.565, 0.362, -0.365, 0.512), (0.480, 0.562, 0.362, -0.372, 0.506),
                 (0.650, 0.550, 0.360, -0.390, 0.490), (0.850, 0.518, 0.353, -0.402, 0.458),
                 (1.050, 0.482, 0.350, -0.412, 0.432), (1.250, 0.452, 0.342, -0.422, 0.416),
                 (1.450, 0.420, 0.332, -0.435, 0.415), (1.650, 0.382, 0.318, -0.450, 0.425),
                 (1.800, 0.360, 0.310, -0.450, 0.430)], p=2.6, k=0.03)

    trousers_f = Field(lambda P: smin(smax(bowl(P), P[:, 2] - 1.93, 0.03), leg(P), 0.050),
                       (-1.05, -0.95, 0.28), (1.05, 0.90, 2.00))
    trousers = quads("Trousers", trousers_f, 680, TROUSERS, h=0.030)

    # ------------------------------------------------------------ arms: one skin from inside the cuff to the fingers

    limb = [(sm.Cone(s0 + arm_v * 0.44 + (0, 0.04, 0), (1.868, 0.465, 2.680), 0.535, 0.552, flat=1.10), 0.0),
            (sm.Cone((1.868, 0.465, 2.680), (2.010, 0.410, 2.170), 0.552, 0.420, flat=1.18), 0.06),
            (sm.Ellipsoid((2.110, 0.355, 1.850), (0.400, 0.550, 0.375), axis=(0.10, 0, -1)), 0.14)]
    fingers = [((2.020, -0.060, 1.720), (1.925, -0.030, 1.335), 0.170, 0.168),
               ((2.165, 0.235, 1.700), (2.070, 0.250, 1.242), 0.178, 0.176),
               ((2.290, 0.590, 1.720), (2.225, 0.570, 1.338), 0.180, 0.176)]
    thumb = [((1.840, 0.080, 2.080), (1.640, -0.110, 1.920), 0.210, 0.200), ((1.640, -0.110, 1.920), (1.452, -0.205, 1.735), 0.200, 0.184)]

    def arm_fn(P):
        d = None
        for shape, k in limb:
            d = shape(P) if d is None else smin(d, shape(P), max(k, 1e-3))
        f = np.full(len(P), 10.0)
        for a, b, ra, rb in fingers:
            f = smin(f, sm.Cone(a, b, ra, rb)(P), 0.004)
        t = smin(*(sm.Cone(a, b, ra, rb)(P) for a, b, ra, rb in thumb), 0.05)
        return smin(smin(d, f, 0.030), t, 0.060)

    arm = quads("Arm", Field(arm_fn, (1.00, -0.60, 0.98), (2.62, 1.20, 3.90), sym=False), 1250, SKIN, h=0.028, tries=4)

    # ------------------------------------------------------------ shoes: long, wide and a little turned out

    turn = math.radians(15)
    toe = np.array((math.sin(turn), -math.cos(turn), 0))
    side = np.array((math.cos(turn), math.sin(turn), 0))
    centre = np.array((0.737, -0.205, 0.0))
    half_l, half_w = 0.742, 0.498

    def shoe_fn(P):
        q = P - centre
        l, w, z = q @ toe / half_l, q @ side / half_w, P[:, 2] - 0.12
        height = 0.430 + 0.025 * np.clip(l, -1, 1)
        up_, down = np.maximum(z, 0) / height, np.maximum(-z, 0) / 0.36      # a domed top on nearly upright sides
        r = np.maximum((np.abs(l) ** 2.5 + np.abs(w) ** 2.5 + up_ ** 2.15 + down ** 2.4) ** (1 / 2.3), 1e-3)
        rad = np.maximum(np.linalg.norm(np.stack([l * half_l, w * half_w, z]), axis=0), 1e-3)
        return smax(rad * (1 - 1 / r), -P[:, 2], 0.050)

    shoe_f = Field(shoe_fn, (0.08, -1.04, -0.07), (1.40, 0.64, 0.66), sym=False)
    shoe = quads("Shoe", shoe_f, 360, SHOE, h=0.024)

    # ------------------------------------------------------------ hide what is buried, then one mesh

    cap_inside = Field(lambda P: np.maximum(np.hypot(P[:, 0], (P - np.array(mid)) @ np.array(fwd)) - 0.555,
                                            -0.130 - (P - np.array(mid)) @ np.array(up)), *nowhere)
    ball_f = Field(sm.Cone(s0, s0 + arm_v * 0.25, ball_r, ball_r, flat=1.17), *nowhere)
    hem = s0 + arm_v * 0.62
    cull(head, (cap_inside, 0.0), (shirt_f, 0.36), (hair_f, 0.03))
    cull(hair, (cap_inside, 0.0), (skull_f, 0.02))
    cull(shirt, (Field(lambda P: P[:, 2] - BELT, *nowhere), 0.02), (Field(neck, *nowhere), 0.14), (ball_f, 0.22))
    cull(trousers, (Field(lambda P: BELT - 0.06 - P[:, 2], *nowhere), 0.0), (shoe_f, 0.12))
    # the arm ends just inside the cuff: higher up it would poke through the sleeve when he lifts it
    cull(arm, (Field(lambda P: (P - hem) @ cuff_v + 0.08, *nowhere, sym=False), 0.0))
    cull(shoe, (Field(leg, *nowhere), 0.17))
    parts.extend((head, hair, shirt, trousers))
    both(arm)
    both(shoe)

    # how far the hanging arm stays from the body, by how far it is turned in from the A-pose
    co = sm._get_co(arm) - s0
    co = co[co @ arm_v > 0.90]
    for t in range(0, 21, 4):
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
        q = np.stack([co[:, 0] * c + co[:, 2] * s, co[:, 1], co[:, 2] * c - co[:, 0] * s], 1) + s0
        print(f"[make] arm {20 - t} degrees out: {min(Field(torso, *nowhere)(q).min(), trousers_f(q).min()):.3f} studs clear")

    for o in parts:
        print(f"[make] {o.name}: {ds.tris(o)} triangles")
    mats = materials(ds)
    for o in parts:                              # joining keeps each face's slot only if every part has the slots
        ds.set_materials(o, mats)
    guard = ds.join(parts, "GuardBig")
    ds.smooth(guard, 50)

    def detail(face):
        """Texture space by what players look at: the face most, the soles least."""
        c, m = face.center, face.material_index
        if m == SKIN and c.z > 4.0 and c.y < 0.1:
            return 1.7                           # the front is laid out straight on, as a group of its own
        if m == SHIRT and abs(c.x) < 0.45 and c.z > 3.64 and c.y < -0.10:
            return 2.0                           # the painted V of the neck, for a clean edge
        if m in (WHITE, PUPIL, LINE, MOUTH, GOLD, NOSE):
            return 1.5
        if m == SKIN and 1.2 < abs(c.x) < 1.70 and 1.4 < c.z < 2.05:
            return 0.91                          # the end of the thumb, on its own: it landed on top of the fingers
        if c.z < 0.06 and face.normal.z < -0.8:
            return 0.25
        return 0.9

    ds.unwrap_weighted(guard, detail, size=TEX_SIZE)

    return guard


def materials(ds):
    """Flat colours (the other guards') with a soft painted shadow where shapes meet, in slot order."""
    def shaded(g, color, rough, shade, reach=0.20, keep=None):
        # skin buried inside another shape sees no light at all: it stays bright, or its dark texels bleed out along
        # the line where the two shapes meet
        ao = g.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 16
        ao.inputs["Distance"].default_value = reach
        dark = g.ramp(ao.outputs["AO"], [(0.0, "#ffffff"), (0.04, "#ffffff"), (0.14, shade), (1.0, "#ffffff")])
        if keep is not None:
            dark = g.mix("#ffffff", dark, keep)
        return g.finish(g.mix(color, dark, 1.0, "MULTIPLY"), rough)

    def flat(name, color, rough, shade, reach=0.20):
        g = ds.Graph(name)
        return shaded(g, color, rough, shade, reach)

    skin = ds.Graph("Skin")
    # the hollow of the ear
    far = skin.math("SQRT", skin.math("ADD", skin.math("POWER", skin.math("ABSOLUTE", skin.maprange(
        skin.y, 0.262, 0.366, clamp=False)), 2.0), skin.math("POWER", skin.math("ABSOLUTE", skin.maprange(
            skin.z, 4.825, 4.952, clamp=False)), 2.0)))
    hollow = skin.math("MULTIPLY", skin.maprange(far, 1.0, 0.25), skin.maprange(skin.math("ABSOLUTE", skin.x), 0.62, 0.64))
    hollow = skin.math("MULTIPLY", hollow, skin.math("GREATER_THAN", skin.z, 4.5))
    hollow = skin.math("MULTIPLY", hollow, skin.math("LESS_THAN", skin.math("ABSOLUTE", skin.x), 0.9))
    shaded(skin, skin.mix("#fdc18c", "#f0a066", skin.math("MULTIPLY", hollow, 0.70)), 0.85, "#d98a5e")

    # the open neck of the shirt is painted: skin in a V between the collar's points
    shirt = ds.Graph("Shirt")
    vee = shirt.math("SUBTRACT", shirt.z, shirt.math("ADD", 3.785, shirt.math(
        "MULTIPLY", shirt.math("ABSOLUTE", shirt.x), 0.907)))
    skin_v = shirt.math("MULTIPLY", shirt.maprange(vee, -0.003, 0.003), shirt.math("LESS_THAN", shirt.y, -0.10))
    # hardly any crease beside the arm: it would stay behind as a smudge when he lifts it. The sleeve keeps its own
    beside = shirt.math("MULTIPLY", shirt.maprange(shirt.math("ABSOLUTE", shirt.x), 0.92, 1.12),
                        shirt.maprange(shirt.z, 2.40, 2.60))
    keep = shirt.math("SUBTRACT", 1.0, shirt.math("MULTIPLY", beside, 0.85))
    shaded(shirt, shirt.mix("#2a3b7a", "#f0ae78", skin_v), 0.85, "#7f86b4", keep=keep)

    # the shoe's sole: a thin dark line above it
    shoe = ds.Graph("Shoe")
    welt = shoe.maprange(shoe.math("ABSOLUTE", shoe.math("SUBTRACT", shoe.z, 0.122)), 0.014, 0.005)
    sole = shoe.mix("#292629", "#211e21", shoe.maprange(shoe.z, 0.124, 0.120))
    shaded(shoe, shoe.mix(sole, "#161417", welt), 0.85, "#8a8a90")

    return [skin.mat,
            shirt.mat,
            flat("Collar", "#2a3b7a", 0.85, "#7f86b4"),
            flat("Trousers", "#1e2954", 0.85, "#7f86b4"),
            flat("Cap", "#293a7a", 0.85, "#7f86b4"),
            flat("Black", "#1f1e21", 0.85, "#8a8a90"),
            shoe.mat,
            flat("Hair", "#5a2814", 0.85, "#a5745a"),
            flat("Nose", "#f7a26a", 0.85, "#e09468"),
            flat("White", "#fdfbf6", 0.35, "#d8cfd0", 0.08),
            flat("Pupil", "#120f0f", 0.6, "#ffffff", 0.02),
            flat("Gold", "#fbc42c", 0.35, "#d99a3c"),
            flat("Buckle", "#6a6365", 0.7, "#8a8a90"),
            flat("Line", "#cf8d58", 0.85, "#ffffff", 0.02),
            flat("Mouth", "#7a3a16", 0.85, "#ffffff", 0.02)]
