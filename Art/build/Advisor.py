"""The senior bank advisor: 5.2 studs to the top of her hair, facing -Y, in the reference's A-pose.

    py -3 Art/kit/make.py Advisor [--bake]

Measured from Vault/Reference Images/characters/civilian_advisor.png (134 pixels a stud, front, side and back view). Built
like the teller and the clerk, whose uniform she wears: soft shapes are distance fields turned into even quads
(kit/human.py), hard ones are lofts. Mirrored left to right, except her hair, eyes, eyebrows and badge.
"""
import math

TEX_SIZE = 1024
PREVIEW_RES = (900, 1000)

(SKIN, NOSE, WHITE, PUPIL, LIP, HAIR, FRAME, VEST, SHIRT, SKIRT, SHOE, GOLD, BOW, BROW) = range(14)

ARM = (0.640, 0.065, -0.766)                     # 40 degrees out from straight down, and a little back
SHOULDER = (0.570, 0.075, 3.100)

# the waistcoat: height, half width, front, back
VEST_ROWS = [(1.880, 1.065, -1.050, 0.990), (2.040, 1.010, -1.045, 0.908), (2.160, 0.962, -1.032, 0.830), (2.220, 0.942, -1.015, 0.796),
             (2.290, 0.900, -0.995, 0.738), (2.365, 0.858, -0.970, 0.680), (2.440, 0.812, -0.948, 0.620), (2.500, 0.780, -0.942, 0.586),
             (2.580, 0.775, -0.952, 0.583), (2.660, 0.770, -0.955, 0.590), (2.735, 0.754, -0.938, 0.588), (2.810, 0.720, -0.895, 0.582),
             (2.885, 0.680, -0.838, 0.567), (2.960, 0.638, -0.762, 0.545), (3.035, 0.605, -0.660, 0.515), (3.110, 0.580, -0.540, 0.478),
             (3.185, 0.566, -0.420, 0.430), (3.245, 0.555, -0.320, 0.385), (3.290, 0.525, -0.230, 0.345), (3.325, 0.450, -0.150, 0.305),
             (3.350, 0.340, -0.090, 0.260)]


# ---------------------------------------------------------------- the R15 rig (kit/rig15.py), in the A-pose above

on_arm = lambda d: tuple(s + a * d for s, a in zip(SHOULDER, ARM))
RIG = {
    "joints": {"LowerTorso": (0, 0.0, 1.55), "UpperTorso": (0, -0.06, 2.25), "Head": (0, -0.06, 3.38),
               "UpperArm": on_arm(0.10), "LowerArm": on_arm(0.68), "Hand": on_arm(1.28),
               "UpperLeg": (0.405, -0.06, 1.00), "LowerLeg": (0.408, 0.10, 0.58), "Foot": (0.415, 0.02, 0.32)},
    # hips low and a little forward, knees low: her shoes swing back under the stiff skirt, not through it.
    # The knees sit towards the back of the leg and bend over a wide band (0.46 to 0.90), or the skin folds
    # real moments of the clips she uses, 913402848 and 913376220 (kit/clips.json), in Blender's axes
    "poses": {"walk1": {"UpperTorso": (6, 1, -1), "LeftUpperArm": (3, -4, -42), "LeftLowerArm": (-35, -1, -1), "RightUpperArm": (-8, 7, 30),
                       "RightLowerArm": (-41, 0, 2), "LeftUpperLeg": (-29, -2, 11), "LeftLowerLeg": (77, 0, -4), "LeftFoot": (1, 1, 0),
                       "RightUpperLeg": (-12, -1, -7), "RightLowerLeg": (17, 3, 3), "RightFoot": (-7, 0, 0)},
              "walk2": {"UpperTorso": (2, 5, -7), "LeftUpperArm": (11, -10, -65), "LeftLowerArm": (-80, 4, -4), "LeftHand": (0, -19, 1),
                       "RightUpperArm": (8, 0, 6), "RightLowerArm": (-29, 1, 1), "RightHand": (-7, -11, -2), "LeftUpperLeg": (9, 6, 11),
                       "LeftLowerLeg": (17, -8, 0), "LeftFoot": (-24, 5, -16), "RightUpperLeg": (-43, 6, -5), "RightLowerLeg": (3, 5, -1),
                       "RightFoot": (6, -2, 2)},
              "run1": {"UpperTorso": (14, 1, 15), "LeftUpperArm": (52, -22, -4), "LeftLowerArm": (-64, 3, -7), "RightUpperArm": (-22, 19, 21),
                       "RightLowerArm": (-85, -6, 7), "LeftUpperLeg": (-55, -8, 2), "LeftLowerLeg": (127, 2, 9), "LeftFoot": (8, -8, 3),
                       "RightUpperLeg": (-1, -4, -4), "RightLowerLeg": (39, 4, 9), "RightFoot": (-5, 4, 7)},
              "run2": {"UpperTorso": (12, 9, -8), "LeftUpperArm": (-8, -18, -23), "LeftLowerArm": (-97, 7, -7), "LeftHand": (-14, -13, -1),
                       "RightUpperArm": (26, 7, 6), "RightLowerArm": (-70, -4, 7), "RightHand": (-41, 1, 6), "LeftUpperLeg": (-31, 5, 3),
                       "LeftLowerLeg": (48, 10, -7), "LeftFoot": (-26, -11, -4), "RightUpperLeg": (-59, 11, 1), "RightLowerLeg": (143, -2, -7),
                       "RightFoot": (12, 13, 0)},
              "run3": {"UpperTorso": (-3, 3, -16), "LeftUpperArm": (0, -23, -35), "LeftLowerArm": (-110, 9, -7), "LeftHand": (4, -12, -18),
                       "RightUpperArm": (60, 4, -11), "RightLowerArm": (-88, -6, 7), "RightHand": (-16, -2, 16), "LeftUpperLeg": (12, 0, 4),
                       "LeftLowerLeg": (60, -2, -8), "LeftFoot": (31, 0, -1), "RightUpperLeg": (-56, 3, 10), "RightLowerLeg": (42, -6, -6),
                       "RightFoot": (-11, -6, -6)}},
    "arm_turn": 2,                               # the build prints how close her hands come to the skirt
    "points": {"HatAttachment": ("Head", (0, 0.0, 5.15)), "GripAttachment": ("Hand", (1.64, 0.16, 1.70)),
               "ShoulderAttachment": ("UpperArm", (0.72, 0.08, 3.20)),
               "BodyBackAttachment": ("UpperTorso", (0, 0.588, 2.70))},     # where her back is upright
    "root": {"size": [2.0, 2.0, 1.0], "centre": [0, 2.00, 0]},              # Roblox studs, HumanoidRootPart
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

        if (lo[2] + hi[2]) / 2 > 3.50:
            kind = "head"                        # hair, glasses and all, turning in the collar
            put(Head=1)
        elif hi[2] < 0.48:
            kind = "shoe"
            put(Foot=1)
        elif along[v].max() > 1.60 and lo[0] > 0.95:
            kind = "hand"
            hand = ramp(along[v], 1.24, 1.42)
            put(LowerArm=1 - hand, Hand=hand)
        elif along[v].max() > 1.10 and lo[0] > 0.30 and lo[2] > 1.60:
            kind = "sleeve"
            fore = ramp(along[v], 0.48, 0.88)
            put(UpperArm=1 - fore, LowerArm=fore)
        elif hi[2] < 1.45 and hi[0] < 0.95 and lo[2] < 0.35:
            kind = "leg"
            shin, foot = 1 - ramp(p[:, 2], 0.46, 0.90), 1 - ramp(p[:, 2], 0.35, 0.50)
            top = 0.95 * ramp(p[:, 2], 0.98, 1.18)       # its open end stays up in the skirt when the thigh is level
            put(UpperLeg=(1 - shin) * (1 - top), LowerLeg=shin * (1 - foot), Foot=shin * foot)
            W[v, ix["LowerTorso"]] = top         # moves with the hips, but stays part of the leg
        elif hi[2] < 2.45 and lo[2] < 1.20:
            kind = "skirt"                       # stiff: her legs swing inside it
            put(LowerTorso=1)
        else:
            kind = "waistcoat and shirt"         # everything on the chest bends the same way, so nothing slides apart
            z = p[:, 2] if (hi - lo).max() > 0.45 else np.full(len(p), p[:, 2].mean())      # a button stays stiff
            low = 0.95 * (1 - ramp(z, 2.16, 2.62))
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
    import sdfmesh as sm
    from human import Field, cull, mirrored, pchip, quads, smax, smin, stack

    nowhere = ((0, 0, 0), (0, 0, 0))             # a field that is only asked, never meshed, needs no box
    parts = []

    def both(obj):
        parts.extend((obj, mirrored(obj)))

    def add_mesh(name, bm):
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        obj = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(obj)
        return obj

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

    # ------------------------------------------------------------ head, neck and ears

    skull = stack([(3.291, 0, 0.150, -0.580, -0.380), (3.317, 0, 0.330, -0.660, -0.280), (3.347, 0, 0.455, -0.715, -0.180), (3.392, 0, 0.545, -0.778, -0.040),
                   (3.444, 0, 0.610, -0.825, 0.120), (3.496, 0, 0.658, -0.850, 0.240), (3.556, 0, 0.705, -0.864, 0.330), (3.631, 0, 0.742, -0.868, 0.400),
                   (3.705, 0, 0.760, -0.866, 0.440), (3.780, 0, 0.767, -0.860, 0.470), (3.854, 0, 0.767, -0.845, 0.500), (3.929, 0, 0.757, -0.808, 0.520),
                   (4.004, 0, 0.738, -0.765, 0.530), (4.078, 0, 0.716, -0.735, 0.540), (4.153, 0, 0.692, -0.718, 0.540), (4.302, 0, 0.642, -0.700, 0.540),
                   (4.451, 0, 0.582, -0.670, 0.520), (4.601, 0, 0.515, -0.620, 0.470), (4.750, 0, 0.410, -0.485, 0.360), (4.825, 0, 0.330, -0.370, 0.270),
                   (4.884, 0, 0.220, -0.250, 0.170)], p=2.02)
    neck = sm.Cone((0, -0.080, 3.00), (0, -0.090, 3.50), 0.330, 0.330)
    skull_f = Field(lambda P: smin(skull(P), neck(P), 0.045), (-0.86, -0.96, 2.90), (0.86, 0.64, 5.00))
    head = quads("Head", skull_f, 1000, SKIN, h=0.034)

    def on(field, X, Z, lo=-1.3, hi=0.2):
        """Where a shape is, straight behind points of the front view."""
        X, Z = np.atleast_1d(np.asarray(X, float)), np.atleast_1d(np.asarray(Z, float))
        ys = np.linspace(lo, hi, 151)
        P = np.stack([np.repeat(X, 151), np.tile(ys, len(X)), np.repeat(Z, 151)], 1)
        i = np.argmax((field(P) < 0).reshape(len(X), 151), axis=1)
        a, b = ys[np.maximum(i - 1, 0)], ys[i]
        for _ in range(14):
            m = (a + b) / 2
            inside = field(np.stack([X, m, Z], 1)) < 0
            a, b = np.where(inside, a, m), np.where(inside, m, b)
        return np.stack([X, b, Z], 1)

    def out_of(field, Q):
        """The way out of a shape at points on it."""
        g = np.stack([field(Q + e) - field(Q - e) for e in np.eye(3) * 2e-3], 1)
        return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)

    def face(X, Z, lift):
        """Points on her face as seen from the front, lifted off the skin."""
        Q = on(skull_f, X, Z)
        return Q + out_of(skull_f, Q) * np.reshape(lift, (-1, 1))

    ear_f = Field(sm.Ellipsoid((0.762, 0.255, 3.890), (0.060, 0.105, 0.150), axis=(0.10, 0.10, 1)), (0.60, 0.10, 3.68), (0.90, 0.42, 4.10), sym=False)
    both(cull(quads("Ear", ear_f, 110, SKIN, h=0.016, tries=2), (skull_f, 0.03)))

    # ------------------------------------------------------------ hair: a full bob, and one big lock swept over her forehead from the parting

    bob = stack([(3.377, 0, 0.430, 0.120, 0.530), (3.420, 0, 0.715, -0.050, 0.715), (3.467, 0, 0.855, -0.150, 0.820), (3.556, 0, 0.990, -0.230, 0.945),
                 (3.646, 0, 1.057, -0.280, 1.030), (3.735, 0, 1.108, -0.300, 1.082), (3.825, 0, 1.138, -0.310, 1.119), (3.914, 0, 1.147, -0.320, 1.134),
                 (4.004, 0, 1.142, -0.330, 1.134), (4.093, 0, 1.120, -0.340, 1.127), (4.183, 0, 1.087, -0.350, 1.097), (4.272, 0, 1.045, -0.370, 1.060),
                 (4.362, 0, 0.990, -0.390, 1.015), (4.451, 0, 0.930, -0.400, 0.970), (4.541, 0, 0.873, -0.410, 0.918), (4.630, 0, 0.820, -0.410, 0.866),
                 (4.720, 0, 0.770, -0.410, 0.806), (4.810, 0, 0.715, -0.400, 0.754), (4.900, 0, 0.640, -0.370, 0.687), (4.990, 0, 0.535, -0.300, 0.604),
                 (5.080, 0, 0.380, -0.180, 0.485), (5.150, 0, 0.190, -0.020, 0.310)], p=2.08, k=0.05)

    # where the bob is cut away, seen from her left side (y, z): under the jaw, round the curl at her cheek, up to the parting
    BARE = np.array([(-2.0, 2.8), (0.313, 2.8), (0.313, 3.377), (0.254, 3.437), (0.104, 3.496), (-0.015, 3.556), (-0.034, 3.610), (-0.007, 3.660),
                     (0.045, 3.698), (0.090, 3.765), (0.104, 3.854), (0.090, 3.951), (0.045, 4.078), (-0.022, 4.190), (-0.090, 4.302), (-0.142, 4.400),
                     (-0.187, 4.526), (-0.209, 4.660), (-0.209, 4.750), (-0.187, 4.840), (-0.134, 4.920), (-0.045, 4.996), (0.030, 5.060), (0.060, 5.300), (-2.0, 5.3)])

    def bare(P):
        """Distance into the bare area: positive on her face, negative where the bob may be."""
        q = P[:, 1:]
        best, inside = np.full(len(q), 1e9), np.zeros(len(q), bool)
        for a, b in zip(BARE, np.roll(BARE, -1, 0)):
            e, w = b - a, q - a
            t = np.clip(w @ e / (e @ e), 0, 1)
            best = np.minimum(best, ((w - t[:, None] * e) ** 2).sum(1))
            up, down = (a[1] <= q[:, 1]) & (b[1] > q[:, 1]), (b[1] <= q[:, 1]) & (a[1] > q[:, 1])
            left = e[0] * w[:, 1] - e[1] * w[:, 0]
            inside ^= (up & (left > 0)) | (down & (left < 0))
        return np.where(inside, 1, -1) * np.sqrt(best)

    soft = pchip([3.38, 3.60, 4.00, 4.60, 5.00, 5.20], [0.10, 0.16, 0.26, 0.20, 0.10, 0.06])       # how round its front edge is
    bob_f = Field(lambda P: smax(bob(P), bare(P), soft(P[:, 2])), (-1.24, -0.50, 3.30), (1.24, 1.24, 5.26))
    bob_o = quads("Bob", bob_f, 1700, HAIR, h=0.040)

    lock = stack([(4.330, -0.164, 0.540, -0.690, 0.120), (4.420, -0.164, 0.565, -0.760, 0.160), (4.541, -0.164, 0.584, -0.808, 0.190), (4.630, -0.164, 0.588, -0.822, 0.200),
                  (4.720, -0.162, 0.588, -0.820, 0.200), (4.810, -0.152, 0.576, -0.796, 0.200), (4.900, -0.130, 0.548, -0.739, 0.200), (4.990, -0.100, 0.502, -0.672, 0.190),
                  (5.080, -0.070, 0.422, -0.560, 0.160), (5.150, -0.060, 0.300, -0.420, 0.080), (5.190, -0.060, 0.130, -0.260, 0.000)], p=2.10, k=0.03)
    FRINGE = pchip([-0.90, -0.724, -0.634, -0.522, -0.373, -0.224, -0.075, 0.075, 0.224, 0.343, 0.450],
                   [4.400, 4.378, 4.374, 4.396, 4.440, 4.498, 4.584, 4.680, 4.764, 4.808, 4.835])                      # its lower edge
    lock_f = Field(lambda P: smax(lock(P), FRINGE(P[:, 0]) - P[:, 2], 0.11), (-0.84, -0.90, 4.30), (0.52, 0.30, 5.28), sym=False)
    lock_o = quads("Lock", lock_f, 800, HAIR, h=0.030)

    # ------------------------------------------------------------ face

    nose_f = Field(sm.Ellipsoid((0, -0.866, 3.955), (0.114, 0.114, 0.100)), (-0.18, -1.04, 3.80), (0.18, -0.68, 4.10))
    parts.append(cull(quads("Nose", nose_f, 170, NOSE, h=0.015, tries=2), (skull_f, 0.02)))

    zero = lambda X, Z: np.zeros(len(X))

    def bulge(cx, cz, rx, rz, high):
        """An eyeball or eyelid standing out of the face."""
        return lambda X, Z: high * np.sqrt(np.clip(1.02 - ((X - cx) / rx) ** 2 - ((Z - cz) / rz) ** 2, 0, 1))

    def disc(name, cx, cz, rx, rz, segs, rims, mat, base=zero):
        """An oval patch on the face: rims are (share of its radius, lift), from the buried edge to the middle."""
        a = np.linspace(0, 2 * math.pi, segs, endpoint=False)
        rings = []
        for k, lift in rims:
            X, Z = cx + rx * k * np.cos(a), cz + rz * k * np.sin(a)
            rings.append([Vector(q) for q in face(X, Z, base(X, Z) + lift)])
        X, Z = np.array([cx]), np.array([cz])
        return ds.loft(name, rings, [mat] * (len(rings) - 1), start=None, end=Vector(face(X, Z, base(X, Z) + rims[-1][1])[0]))

    def patch(name, cx, xs, top, low, rows, edge, mid, mat, base=zero, taper=0.18):
        """A sheet on the face between two curves over x - cx, its rim tucked under the skin and its middle puffed."""
        xs = np.asarray(xs, float)
        X = np.repeat(np.r_[xs[0] - 0.003, xs, xs[-1] + 0.003], rows + 2)
        C = np.clip(X, xs[0], xs[-1])
        T, B = top(C), low(C)
        s = np.tile(np.r_[0, np.linspace(0, 1, rows), 1], len(xs) + 2)
        rim = np.tile(np.r_[0.003, np.zeros(rows), -0.003], len(xs) + 2)
        puff = np.sqrt(np.clip(4 * s * (1 - s), 0, 1)) * np.clip((1 - np.abs(X) / xs[-1]) / taper, 0, 1) ** 0.5
        i = np.repeat(np.arange(len(xs) + 2), rows + 2)
        j = np.tile(np.arange(rows + 2), len(xs) + 2)
        buried = (i == 0) | (i == len(xs) + 1) | (j == 0) | (j == rows + 1)
        Z = T + (B - T) * s + rim
        Q = face(X + cx, Z, np.where(buried, -0.016, base(X + cx, Z) + edge + (mid - edge) * puff))
        bm = bmesh.new()
        vs = [bm.verts.new(q) for q in Q]
        w = rows + 2
        for a in range(len(xs) + 1):
            for b in range(w - 1):
                bm.faces.new((vs[a * w + b], vs[a * w + b + 1], vs[(a + 1) * w + b + 1], vs[(a + 1) * w + b])).material_index = mat
        return add_mesh(name, bm)

    spread = lambda w, n: w * np.sin(np.linspace(-math.pi / 2, math.pi / 2, n))                # closer together at the ends
    arc = lambda r, h: lambda X: h * np.sqrt(np.clip(1 - (X / r) ** 2, 0, 1))
    LID = 4.250                                  # both eyes are half shut: white below this height, eyelid above
    for name, cx, rx, px, pr in (("L", 0.328, 0.166, 0.291, 0.081), ("R", -0.295, 0.174, -0.243, 0.086)):
        ball = bulge(cx, LID, rx, 0.160, 0.050)
        parts.append(patch("Eye" + name, cx, spread(rx, 19), lambda X: np.full(len(X), LID), lambda X, r=rx: LID - arc(r, 0.155)(X), 6, 0.0, 0.0, WHITE, ball))
        parts.append(disc("Pupil" + name, px, 4.194, pr, 0.078, 20, [(1.02, -0.007), (0.96, 0.006), (0.62, 0.007), (0.30, 0.007)], PUPIL, ball))
    lid = bulge(0.328, LID, 0.166, 0.160, 0.042)
    parts.append(patch("Lid", 0.328, spread(0.166, 17), lambda X: LID + arc(0.166, 0.160)(X), lambda X: np.full(len(X), LID), 6, 0.0, 0.0, SKIN, lid))
    for x, ball in ((0.254, bulge(0.328, LID, 0.166, 0.160, 0.050)), (-0.268, bulge(-0.295, LID, 0.174, 0.160, 0.050))):
        parts.append(disc("Glint", x, 4.208, 0.019, 0.015, 12, [(1.02, 0.002), (0.94, 0.0105), (0.5, 0.0115)], WHITE, ball))

    # the heavy upper lids: a thick flat one on her right, a thinner one on her left; and the raised eyebrow over it
    pts = face([-0.496, -0.390, -0.260, -0.150], [4.253, 4.257, 4.257, 4.254], 0.036)
    parts.append(tube("LashR", pts, [0.038, 0.040, 0.040, 0.038], (0, 1, 0), 10, per=3, mat=FRAME, flat=0.95))
    pts = face([0.180, 0.240, 0.330, 0.430, 0.520], [4.240, 4.256, 4.263, 4.259, 4.250], 0.034)
    parts.append(tube("LashL", pts, [0.022, 0.028, 0.030, 0.028, 0.025], (0, 1, 0), 10, per=3, mat=FRAME, flat=1.0))
    brow = [(0.178, 4.392, 0.024), (0.243, 4.478, 0.044), (0.302, 4.534, 0.052), (0.369, 4.556, 0.055), (0.433, 4.536, 0.047), (0.479, 4.492, 0.030), (0.498, 4.462, 0.017)]
    pts = face([b[0] for b in brow], [b[1] for b in brow], 0.012)
    parts.append(tube("Brow", pts, [b[2] for b in brow], (0, 1, 0.1), 10, per=3, mat=BROW, flat=0.70))

    even = lambda half: (lambda f: lambda X: f(np.abs(X)))(pchip(*zip(*half)))                 # a curve given for her left, the same on her right
    lip_top = even([(0, 3.768), (0.024, 3.781), (0.049, 3.794), (0.078, 3.783), (0.110, 3.746), (0.138, 3.704), (0.157, 3.690)])
    seam_ = even([(0, 3.699), (0.050, 3.704), (0.090, 3.698), (0.130, 3.686), (0.157, 3.682)])
    lip_low = even([(0, 3.593), (0.050, 3.600), (0.090, 3.627), (0.120, 3.660), (0.138, 3.682)])
    parts.append(patch("LipTop", 0, spread(0.157, 21), lip_top, lambda X: seam_(X) + 0.002, 7, 0.002, 0.072, LIP, taper=0.80))
    parts.append(patch("LipLow", 0, spread(0.138, 19), lambda X: seam_(X) - 0.002, lip_low, 7, 0.002, 0.064, LIP, taper=0.80))

    # ------------------------------------------------------------ half-moon glasses, low on her nose

    wrap, lean = math.radians(31), math.radians(15)
    g_u, g_v = Vector((math.cos(wrap), math.sin(wrap), 0)), Vector((0, math.sin(lean), math.cos(lean)))
    g_v = (g_v - g_u * g_v.dot(g_u)).normalized()
    g_w = g_u.cross(g_v)
    g_c = Vector((0.346, -0.802, 4.076))         # the middle of the straight bar
    g_a, g_b, g_r = 0.239 / math.cos(wrap), 0.212, 0.0245

    def half_moon():
        """A round bar along the straight top and round the half moon below it."""
        path = [(g_a * math.cos(t), -g_b * math.sin(t)) for t in np.linspace(0, math.pi, 23)] + [(x, 0.0) for x in np.linspace(-g_a, g_a, 10)[1:-1]]
        n, sides = len(path), 8
        bm = bmesh.new()
        rows = []
        for i, (a, b) in enumerate(path):
            p, q = np.array(path[i - 1]), np.array(path[(i + 1) % n])
            here = np.array((a, b))
            t0, t1 = (here - p) / np.linalg.norm(here - p), (q - here) / np.linalg.norm(q - here)
            t = (t0 + t1) / np.linalg.norm(t0 + t1)
            out_ = g_u * t[1] - g_v * t[0]
            wide = 1 / max(float(t @ t0), 0.75)  # the corners stay as thick as the bar
            c = g_c + g_u * a + g_v * b
            rows.append([bm.verts.new(c + (out_ * math.cos(k) * wide + g_w * math.sin(k)) * g_r) for k in (2 * math.pi * j / sides for j in range(sides))])
        for i in range(n):
            a, b = rows[i], rows[(i + 1) % n]
            for k in range(sides):
                bm.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k])).material_index = FRAME
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return add_mesh("Rim", bm)

    rim_o = half_moon()
    for _ in range(40):                          # as close to her face as they fit
        clear = float(skull_f(sm._get_co(rim_o)).min())
        if abs(clear - 0.012) < 0.001:
            break
        push = Vector((0, clear - 0.012, 0))
        g_c += push
        sm._set_co(rim_o, sm._get_co(rim_o) + np.array(push))
    print(f"[make] glasses {clear:.3f} clear of the skin, the bar's middle at y {g_c.y:.3f}")
    both(rim_o)
    inner, outer = g_c - g_u * g_a, g_c + g_u * g_a
    parts.append(tube("Bridge", [(-inner.x, inner.y, 4.040), (-inner.x * 0.45, inner.y - 0.030, 4.060), (0, inner.y - 0.040, 4.066), (inner.x * 0.45, inner.y - 0.030, 4.060), (inner.x, inner.y, 4.040)],
                      [0.024] * 5, (0, 1, 0), 8, per=2, mat=FRAME))
    both(tube("Temple", [outer + Vector((-0.020, -0.004, 0.006)), outer + Vector((0.045, 0.045, 0.008)), (0.690, -0.420, 4.092), (0.742, -0.230, 4.098), (0.754, 0.000, 4.100), (0.750, 0.180, 4.100)],
              [0.034, 0.041, 0.042, 0.042, 0.042, 0.042], (1, 0, 0), 8, per=2, mat=FRAME, flat=0.60))

    # ------------------------------------------------------------ the waistcoat: rings round her, from a pointed hem to the shoulders

    cols = list(zip(*VEST_ROWS))
    v_w, v_f, v_b = (pchip(cols[0], c) for c in cols[1:])
    boxy = pchip([1.85, 2.50, 2.90, 3.36], [2.20, 2.35, 2.70, 3.10])
    boxy_back = pchip([1.85, 2.45, 2.75, 3.08, 3.36], [2.20, 2.60, 4.60, 5.60, 2.90])

    def hem(x, back):
        """The lower edge: a notch in the middle of the front and a point on each side of it."""
        if back:
            return 2.150 - 0.105 * (1 - min(abs(x) / 0.96, 1) ** 2)
        return float(np.interp(abs(x), [0, 0.014, 0.290, 0.345, 0.670, 0.960], [2.136, 2.126, 1.916, 1.914, 2.020, 2.150]))

    def vest_at(ang, z, k=1.0):
        w, f, b, q = float(v_w(z)) * k, float(v_f(z)), float(v_b(z)), float((boxy_back if abs(ang) > 90 else boxy)(z))
        c, h = (f + b) / 2, (b - f) / 2 * k
        s, co = math.sin(math.radians(ang)), math.cos(math.radians(ang))
        return Vector((w * math.copysign(abs(s) ** (2 / q), s), c - h * math.copysign(abs(co) ** (2 / q), co), z))

    half = [0, 4, 8.5, 13, 17, 21, 26, 33, 42, 52, 63, 76, 90, 104, 118, 132, 146, 159, 170]
    angs = half + [180] + [-v for v in half[:0:-1]]
    flat_z = [2.230, 2.310, 2.390, 2.455, 2.510, 2.580, 2.660, 2.740, 2.820, 2.900, 2.980, 3.060, 3.135, 3.200, 3.250, 3.290, 3.322, 3.344]
    base = [vest_at(v, hem(vest_at(v, 2.06).x, abs(v) > 90)) for v in angs]
    rows = []
    for k, up in ((0.76, 0.150), (0.940, 0.014), (0.980, -0.004)):       # the hem turns under
        rows.append([Vector((p.x * k, (p.y + 0.10) * k - 0.10, p.z + up)) for p in base])
    rows.append([p + Vector((0, 0, 0.014)) for p in base])
    rows += [[vest_at(v, z) for v in angs] for z in flat_z]
    parts.append(ds.loft("Vest", rows, [VEST] * (len(rows) - 1), start=None, end=(0, 0.080, 3.352)))

    def vest_fn(P):
        z = np.clip(P[:, 2], 1.90, 3.35)
        w, f, b = v_w(z), v_f(z), v_b(z)
        x, y = P[:, 0], P[:, 1] - (f + b) / 2
        q = np.where(y > 0, boxy_back(z), boxy(z))
        r = np.maximum((np.abs(x / w) ** q + np.abs(y * 2 / (b - f)) ** q) ** (1 / q), 1e-3)
        return np.maximum.reduce([np.maximum(np.hypot(x, y), 1e-3) * (1 - 1 / r), P[:, 2] - 3.35, 1.92 - P[:, 2]])

    vest_f = Field(vest_fn, *nowhere)

    def chest(x, z):
        """A point on her front and the way out of it."""
        q = on(vest_f, x, z)
        return Vector(q[0]), Vector(out_of(vest_f, q)[0])

    for i, z in enumerate((2.545, 2.285)):
        c, n = chest(0, z)
        up = Vector((1, 0, 0)).cross(n).normalized()
        prof = [(0.074, -0.02), (0.088, 0.010), (0.090, 0.028), (0.079, 0.048), (0.051, 0.061), (0.024, 0.066)]
        parts.append(ds.loft(f"Button{i}", [ds.ellipse_ring(c + n * h, (1, 0, 0), up, r, r, 18) for r, h in prof], [GOLD] * 5, start=None, end=c + n * 0.067))

    # the badge, on her left
    c, n = chest(0.452, 2.790)
    u = Vector((0, 0, 1)).cross(n).normalized()
    u = u if u.x > 0 else -u
    v = n.cross(u)
    v = v if v.z > 0 else -v
    rows = []
    for grow, h in ((0.0, -0.060), (0.0, 0.024), (-0.006, 0.034), (-0.016, 0.039)):
        ring = []
        for cx, cy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
            for t in (0, 30, 60, 90):
                r = 0.044 + grow
                ring.append(c + n * h + u * (cx * 0.132 + r * math.cos(math.radians(a0 + t))) + v * (cy * 0.046 + r * math.sin(math.radians(a0 + t))))
        rows.append(ring)
    parts.append(ds.loft("Badge", rows, [GOLD] * 3, start=None, end=c + n * 0.039))

    # ------------------------------------------------------------ shirt collar and bow tie

    tops = [(0.006, -0.560, 3.200), (0.130, -0.500, 3.270), (0.270, -0.390, 3.330), (0.370, -0.230, 3.370), (0.405, -0.060, 3.400), (0.370, 0.110, 3.425), (0.240, 0.235, 3.440), (0, 0.290, 3.445)]
    lows = [(0.225, 0, 3.030), (0.335, 0, 3.090), (0.420, 0, 3.165), (0.480, -0.215, 3.240), (0.500, -0.010, 3.300), (0.450, 0.200, 3.325), (0.290, 0.335, 3.325), (0, 0.390, 3.315)]
    lows = [(x, float(on(vest_f, x, z)[0][1]) - 0.012, z) if i < 3 else (x, y, z) for i, (x, y, z) in enumerate(lows)]
    flap = []
    for t, b in zip(ds.spline(tops, 3), ds.spline(lows, 3)):
        outward = Vector((t.x + b.x, t.y + b.y + 0.10, 0.45)).normalized()
        m = (t + b) / 2 + outward * 0.018
        flap.append([t - outward * 0.040, t + outward * 0.014, m + outward * 0.018, b + outward * 0.026, b + outward * 0.004 - Vector((0, 0, 0.014)), b - outward * 0.060])
    both(ds.loft("Collar", flap, [SHIRT] * (len(flap) - 1), end=None))

    rows = []
    for x, h, d, z in ((0.028, 0.055, 0.052, 3.140), (0.073, 0.064, 0.055, 3.139), (0.109, 0.092, 0.067, 3.137), (0.154, 0.124, 0.079, 3.135),
                       (0.203, 0.146, 0.086, 3.134), (0.252, 0.153, 0.086, 3.133), (0.290, 0.146, 0.077, 3.132), (0.316, 0.122, 0.060, 3.131), (0.330, 0.080, 0.036, 3.130)):
        c = Vector((x, -0.700 + 0.55 * x * x, z))
        ring = []
        for i in range(18):
            t = 2 * math.pi * i / 18
            ca, sa = math.cos(t), math.sin(t)
            ring.append(c + Vector((0, -d * math.copysign(abs(ca) ** 0.9, ca), h * math.copysign(abs(sa) ** 0.8, sa))))
        rows.append(ring)
    both(ds.loft("Bow", rows, [BOW] * 8, start=None, end=(0.334, -0.638, 3.130)))
    knot_f = Field(sm.Box((0, -0.716, 3.138), (0.078, 0.076, 0.097), rr=0.050, axis=(0, 0.10, 1)), (-0.14, -0.86, 2.98), (0.14, -0.56, 3.30))
    parts.append(quads("Knot", knot_f, 120, BOW, h=0.013, tries=2))

    # ------------------------------------------------------------ sleeves and hands

    s0, arm_v = np.array(SHOULDER), np.array(ARM) / np.linalg.norm(ARM)
    across = np.cross((0, 1, 0), arm_v)
    across = across / np.linalg.norm(across)
    back = np.cross(arm_v, across)
    back = back if back[1] > 0 else -back

    def along(d, r, ry, segs=20):
        return ds.ellipse_ring(s0 + arm_v * d, -across, back, r, ry, segs)

    def hole(dx, dy, dz, r, ry):
        return ds.ellipse_ring(s0 + np.array((dx, dy, dz)), (0, 0, 1), (0, 1, 0), r, ry, 20)

    tube_ = [(0.340, 0.242, 0.325), (0.500, 0.241, 0.318), (0.620, 0.239, 0.313), (0.740, 0.236, 0.310), (0.880, 0.231, 0.304), (1.060, 0.224, 0.297)]
    hem_ = [(1.235, 0.216, 0.291), (1.270, 0.214, 0.289), (1.280, 0.205, 0.280), (1.200, 0.174, 0.249)]
    rows = [hole(-0.200, -0.010, -0.150, 0.210, 0.190), hole(-0.120, 0.000, -0.140, 0.282, 0.260), hole(-0.065, 0.005, -0.135, 0.303, 0.300),
            hole(-0.020, 0.008, -0.135, 0.303, 0.320), ds.ellipse_ring(s0 + np.array((0.090, 0.010, -0.150)), (0.500, 0, 0.866), (0, 1, 0), 0.236, 0.330, 20)]
    rows += [along(*r) for r in tube_ + hem_]
    both(ds.loft("Sleeve", rows, [SHIRT] * (len(rows) - 1), start=tuple(s0 + np.array((-0.225, -0.010, -0.150))), end=None))

    wrist = s0 + arm_v * 1.28
    limb = [(sm.Cone(s0 + arm_v * 1.13, wrist, 0.150, 0.163, flat=1.42), 0.0),
            (sm.Cone(wrist + arm_v * 0.03, (1.565, 0.170, 1.985), 0.168, 0.212, flat=1.45), 0.05),
            (sm.Ellipsoid((1.640, 0.180, 1.905), (0.205, 0.335, 0.235), axis=(0.42, 0, -0.91), side=(0.91, 0, 0.42)), 0.06)]
    fingers = [sm.Cone(p, q, a, b) for p, q, a, b in (((1.645, 0.030, 1.820), (1.668, 0.022, 1.566), 0.106, 0.100), ((1.715, 0.245, 1.810), (1.732, 0.250, 1.542), 0.106, 0.100),
                                                      ((1.785, 0.445, 1.815), (1.815, 0.462, 1.625), 0.100, 0.095))]
    thumb = [sm.Cone((1.440, 0.010, 2.010), (1.335, -0.118, 1.850), 0.135, 0.116), sm.Cone((1.335, -0.118, 1.850), (1.330, -0.160, 1.705), 0.116, 0.104)]

    def hand_fn(P):
        d = None
        for shape, k in limb:
            d = shape(P) if d is None else smin(d, shape(P), max(k, 1e-3))
        f = np.full(len(P), 10.0)
        for finger in fingers:
            f = smin(f, finger(P), 0.004)
        return smin(smin(d, f, 0.034), smin(thumb[0](P), thumb[1](P), 0.03), 0.048)

    hand_f = Field(hand_fn, (1.02, -0.36, 1.34), (2.00, 0.66, 2.44), sym=False)
    hand = quads("Hand", hand_f, 900, SKIN, h=0.017, tries=5)
    cull(hand, (Field(lambda P: (P - s0) @ arm_v - 1.205, *nowhere, sym=False), 0.0))
    both(hand)

    # ------------------------------------------------------------ skirt, legs and shoes

    skirt_rows = [(0.862, 0.720, -0.660, 0.590), (0.868, 0.815, -0.750, 0.670), (0.888, 0.892, -0.812, 0.722), (0.922, 0.955, -0.858, 0.762), (0.970, 1.010, -0.896, 0.798),
                  (1.030, 1.056, -0.930, 0.834), (1.105, 1.098, -0.962, 0.868), (1.198, 1.130, -0.993, 0.903), (1.317, 1.146, -1.013, 0.940), (1.437, 1.149, -1.024, 0.968),
                  (1.556, 1.142, -1.029, 0.980), (1.675, 1.127, -1.028, 0.978), (1.795, 1.097, -1.020, 0.962), (1.914, 1.052, -1.005, 0.925), (2.034, 0.992, -0.985, 0.868),
                  (2.123, 0.935, -0.955, 0.805), (2.240, 0.840, -0.890, 0.700), (2.340, 0.740, -0.800, 0.580)]
    square = pchip([0.85, 1.50, 2.35], [2.30, 2.18, 2.12])

    def skirt_ring(z, w, f, b, segs=44):
        ring, p = [], float(square(z))
        for i in range(segs):
            t = 2 * math.pi * i / segs
            s, c_ = math.sin(t), math.cos(t)
            ring.append(Vector((w * math.copysign(abs(s) ** (2 / p), s), (f + b) / 2 - (b - f) / 2 * math.copysign(abs(c_) ** (2 / p), c_), z)))
        return ring

    under = [(1.340, 0.980, -0.850, 0.790), (0.900, 0.770, -0.705, 0.632)]             # up inside, so nobody sees through her from below
    rows = [skirt_ring(*r) for r in under + skirt_rows]
    parts.append(ds.loft("Skirt", rows, [SKIRT] * (len(rows) - 1), start=(0, -0.030, 1.370), end=None))

    leg = stack([(0.200, 0.420, 0.222, -0.170, 0.312), (0.310, 0.419, 0.238, -0.180, 0.328), (0.400, 0.415, 0.262, -0.189, 0.352), (0.480, 0.412, 0.270, -0.194, 0.362), (0.600, 0.408, 0.288, -0.212, 0.374),
                 (0.720, 0.407, 0.309, -0.240, 0.400), (0.840, 0.408, 0.326, -0.268, 0.424), (1.100, 0.405, 0.336, -0.285, 0.440), (1.300, 0.405, 0.336, -0.285, 0.440)], p=2.1, k=0.03)
    yaw = math.radians(14)
    toe, side = np.array((math.sin(yaw), -math.cos(yaw), 0)), np.array((math.cos(yaw), math.sin(yaw), 0))
    centre, half_l, half_w = np.array((0.487, -0.100, 0.0)), 0.528, 0.346
    mouth, mouth_l, mouth_w = -0.0975, 0.3875, 0.300                        # the shoe's opening: middle, half length and half width
    rim = pchip([-0.60, -0.485, -0.350, -0.150, 0.050, 0.200, 0.290, 0.60], [0.352, 0.350, 0.325, 0.264, 0.245, 0.266, 0.300, 0.30])
    instep = sm.Cone((0.425, 0.060, 0.240), centre + toe * 0.170 + np.array((0, 0, 0.130)), 0.262, 0.270, flat=0.72, side=side)
    sole = sm.Ellipsoid(centre + toe * mouth + np.array((0, 0, 0.190)), (0.297, 0.380, 0.160), axis=(0, 0, 1), side=side)       # fills the opening
    foot_f = Field(lambda P: smin(smin(leg(P), instep(P), 0.11), sole(P), 0.06), (-0.02, -0.64, 0.00), (0.92, 0.54, 1.34), sym=False)
    foot = quads("Leg", foot_f, 460, SKIN, h=0.022)

    # the shoe: rings from the lining over the edge of the opening, down the outside and under the sole
    segs = 30
    turn_ = [2 * math.pi * i / segs for i in range(segs)]

    def shoe_ring(out_, grow, drop, z=None):
        """out_: 0 at the opening's edge, 1 at the widest outline."""
        ring = []
        for t in turn_:
            c, s_ = math.cos(t), math.sin(t)
            p = 2.15 if c > 0 else 2.15 + 0.75 * -c
            l0, w0 = mouth + mouth_l * c * grow, mouth_w * s_ * grow
            l1, w1 = half_l * math.copysign(abs(c) ** (2 / p), c) * grow, half_w * math.copysign(abs(s_) ** (2 / p), s_) * grow
            top = float(rim(mouth + mouth_l * c))
            up = 0.085 + (top - 0.085) * drop if z is None else z
            ring.append(Vector(centre + toe * (l0 + (l1 - l0) * out_) + side * (w0 + (w1 - w0) * out_) + np.array((0, 0, up))))
        return ring

    rows = [shoe_ring(0, 0.82, 0.62), shoe_ring(0, 0.955, 0.965), shoe_ring(0, 0.985, 1.0)]
    for deg in (0, 24, 45, 66, 90):
        t = math.radians(deg)
        rows.append(shoe_ring(math.sin(t) ** (2 / 2.2), 1.0, max(math.cos(t), 0.0) ** (2 / 2.2)))
    rows += [shoe_ring(1, 0.990, 0, 0.040), shoe_ring(1, 0.965, 0, 0.012), shoe_ring(1, 0.925, 0, 0.000)]
    shoe = ds.loft("Shoe", rows, [SHOE] * (len(rows) - 1), start=None, end=Vector(centre))

    # ------------------------------------------------------------ hide what is buried, then one mesh

    cull(head, (bob_f, 0.06), (lock_f, 0.06), (Field(lambda P: P[:, 2] - 3.06, *nowhere), 0.0))
    cull(bob_o, (skull_f, 0.10), (lock_f, 0.07))
    cull(lock_o, (skull_f, 0.08), (bob_f, 0.07))
    for o in parts:
        if o.name.startswith("Ear"):
            cull(o, (bob_f, 0.03))
    in_shoe = Field(lambda P: P[:, 2] - rim((P - centre) @ toe), *nowhere, sym=False)
    cull(foot, (in_shoe, 0.085), (Field(lambda P: 1.26 - P[:, 2], *nowhere), 0.0))
    parts.extend((head, bob_o, lock_o))
    both(foot)
    both(shoe)

    # how far the hands may come down: the arm turned about the shoulder joint
    skirt_cols = list(zip(*skirt_rows))
    s_w, s_f, s_b = (pchip(skirt_cols[0], c) for c in skirt_cols[1:])

    def skirt_fn(P):
        z = np.clip(P[:, 2], 0.87, 2.34)
        w, f, b, p = s_w(z), s_f(z), s_b(z), square(z)
        x, y = P[:, 0], P[:, 1] - (f + b) / 2
        r = np.maximum((np.abs(x / w) ** p + np.abs(y * 2 / (b - f)) ** p) ** (1 / p), 1e-3)
        return np.maximum.reduce([np.maximum(np.hypot(x, y), 1e-3) * (1 - 1 / r), P[:, 2] - 2.34, 0.87 - P[:, 2]])

    arm_co, pivot = np.concatenate([sm._get_co(o) for o in parts if o.name in ("Hand", "Sleeve")]), np.array(RIG["joints"]["UpperArm"])
    arm_co = arm_co[(arm_co - s0) @ arm_v > 0.95]
    for t in (0, 2, 4, 6, 8):
        a = math.radians(t)
        q = arm_co - pivot
        q = np.stack([q[:, 0] * math.cos(a) + q[:, 2] * math.sin(a), q[:, 1], -q[:, 0] * math.sin(a) + q[:, 2] * math.cos(a)], 1) + pivot
        print(f"[make] arm {40 - t} degrees out: {min(vest_f(q).min(), skirt_fn(q).min()):.3f} studs clear")

    for o in parts:
        print(f"[make] {o.name}: {ds.tris(o)} triangles")
    mats = materials(ds)
    for o in parts:                              # joining keeps each face's slot only if every part has the slots
        ds.set_materials(o, mats)
    her = ds.join(parts, "Advisor")
    ds.smooth(her, 50)

    def detail(face_):
        """Texture space by what players look at: the face most, the soles least."""
        c_, m = face_.center, face_.material_index
        if m == SKIN and c_.z > 3.25 and c_.y < 0.1:
            return 1.5
        if m == VEST and abs(c_.x) < 0.42 and c_.y < 0 and c_.z > 2.05:
            return 1.6                           # the painted shirt front, for a clean edge
        if m in (WHITE, PUPIL, LIP, GOLD, NOSE, BROW, BOW):
            return 1.4
        if m == SKIN and abs(c_.x) > 1.05 and c_.z < 2.6:                       # a hand in three patches, so none can fold over itself
            if abs(c_.x) < 1.43 and c_.z < 1.98:
                return 0.92                      # the thumb
            return 0.93 if face_.normal.x * math.copysign(0.766, c_.x) + face_.normal.z * 0.640 > 0 else 0.9
        if c_.z < 0.03 and face_.normal.z < -0.8 or m == SKIRT and face_.normal.z < -0.5:
            return 0.25
        return 0.9

    ds.unwrap_weighted(her, detail, size=TEX_SIZE)
    return her


def materials(ds):
    """Flat colours with a soft painted shadow where shapes meet, in slot order.

    Skirt and waistcoat have a short one (0.09): further, her hands and sleeves leave a dark spot that stays when they move."""
    def shaded(g, color, rough, shade, reach=0.16, clear=None):
        ao = g.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 16
        ao.inputs["Distance"].default_value = reach
        dark = g.ramp(ao.outputs["AO"], [(0.0, "#ffffff"), (0.04, "#ffffff"), (0.14, shade), (1.0, "#ffffff")])
        if clear is not None:                                      # no painted shadow where this is 1
            dark = g.mix(dark, "#ffffff", clear)
        return g.finish(g.mix(color, dark, 1.0, "MULTIPLY"), rough)

    def flat(name, color, rough, shade, reach=0.16):
        return shaded(ds.Graph(name), color, rough, shade, reach)

    # painted on the waistcoat: the shirt in its neckline
    vest = ds.Graph("Vest")
    side, front = vest.math("ABSOLUTE", vest.x), vest.math("LESS_THAN", vest.y, -0.10)
    low = vest.maprange(vest.z, 2.735, 2.980, 0.0, 0.232, clamp=False)
    high = vest.maprange(vest.z, 2.980, 3.250, 0.232, 0.420, clamp=False)
    edge = vest.mixf(low, high, vest.math("GREATER_THAN", vest.z, 2.980))
    shirt = vest.math("MULTIPLY", front, vest.maprange(vest.math("SUBTRACT", edge, side), -0.003, 0.003))
    # where her sleeves rest against it a painted shadow would stay behind as a dark V when she lifts her arms
    under_arm = vest.math("MULTIPLY", vest.math("MULTIPLY", vest.maprange(side, 0.56, 0.66), vest.maprange(vest.y, -0.55, -0.42)),
                          vest.math("MULTIPLY", vest.maprange(vest.z, 2.98, 2.86), vest.maprange(vest.z, 2.17, 2.22)))
    shaded(vest, vest.mix("#103f29", "#f8f4f1", shirt), 0.85, "#8a9a92", 0.09, under_arm)

    # the hair: silver on top, darker underneath
    hair = ds.Graph("Hair")
    tone = hair.mix("#8f817a", "#bfb4b0", hair.maprange(hair.z, 3.42, 3.95))
    tone = hair.mix(tone, "#cdc3c1", hair.maprange(hair.z, 4.10, 5.10))
    fade = hair.math("MULTIPLY", hair.maprange(hair.z, 4.52, 4.10), hair.maprange(hair.math("ABSOLUTE", hair.x), 0.55, 0.75))
    for y, ry, rz, dark in ((-0.05, 0.56, 0.52, 0.55), (0.0, 0.87, 0.60, 0.40)):                 # the edges of two locks curling under at each side
        a, b = hair.math("DIVIDE", hair.math("SUBTRACT", hair.y, y), ry), hair.math("DIVIDE", hair.math("SUBTRACT", hair.z, 4.0), rz)
        far = hair.math("SQRT", hair.math("ADD", hair.math("MULTIPLY", a, a), hair.math("MULTIPLY", b, b)))
        fold = hair.math("MULTIPLY", hair.maprange(far, 0.985, 1.005), hair.maprange(far, 1.16, 1.0))
        tone = hair.mix(tone, "#8a7c75", hair.math("MULTIPLY", hair.math("MULTIPLY", fold, fade), dark))
    shaded(hair, tone, 0.80, "#a5968f", 0.24)

    # the lips: darker where they meet
    lip = ds.Graph("Lip")
    crease = lip.maprange(lip.math("ABSOLUTE", lip.math("SUBTRACT", lip.z, 3.696)), 0.004, 0.030)
    shaded(lip, lip.mix("#b83f39", "#dc5f56", crease), 0.55, "#ffffff", 0.02)

    # the shoe's sole: a thin dark line above it
    shoe = ds.Graph("Shoe")
    welt = shoe.maprange(shoe.math("ABSOLUTE", shoe.math("SUBTRACT", shoe.z, 0.075)), 0.010, 0.004)
    shaded(shoe, shoe.mix("#231a17", "#120d0b", welt), 0.55, "#8a8a90")

    return [flat("Skin", "#ffc695", 0.85, "#f2b896", 0.09), flat("Nose", "#ff9e74", 0.80, "#f09a78", 0.11), flat("White", "#f7eee9", 0.35, "#d9cbc4", 0.08),
            flat("Pupil", "#1c1412", 0.35, "#ffffff", 0.02), lip.mat, hair.mat, flat("Frame", "#2a2321", 0.60, "#ffffff", 0.02), vest.mat,
            flat("Shirt", "#f8f4f1", 0.85, "#cfc4c2"), flat("Skirt", "#3c3835", 0.85, "#8c8684", 0.09), shoe.mat, flat("Gold", "#efb034", 0.35, "#c98a34"),
            flat("Bow", "#184330", 0.80, "#6f8a7c", 0.10), flat("Brow", "#574b45", 0.80, "#ffffff", 0.02)]
