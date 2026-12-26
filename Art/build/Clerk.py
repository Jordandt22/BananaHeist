"""The young bank clerk: 5.65 studs to the top of his hair, facing -Y, in the reference's A-pose.

    py -3 Art/kit/make.py Clerk [--bake]

Measured from Vault/Reference Images/characters/civilian_clerk.png (125 pixels a stud, front, side and back view). Built
like the teller, whose uniform he wears: soft shapes are distance fields turned into even quads (kit/human.py), hard ones
are lofts. Eyes, mouth and freckles are thin patches that follow his face. Mirrored left to right, except his hair, the
badge and the glint in his eyes.
"""
import math

TEX_SIZE = 1024
PREVIEW_RES = (900, 1000)

(SKIN, NOSE, WHITE, PUPIL, MOUTH, HAIR, VEST, SHIRT, TROUSERS, SHOE, GOLD, BOW, BROW, FRECKLE, TEETH) = range(15)

ARM = (0.597, 0.090, -0.797)                     # 37 degrees out from straight down, and a little back
SHOULDER = (0.365, 0.120, 2.985)

# the waistcoat: height, half width, front, back
VEST_ROWS = [(2.090, 0.420, -0.342, 0.316), (2.200, 0.416, -0.340, 0.312), (2.300, 0.404, -0.335, 0.298), (2.420, 0.376, -0.330, 0.284),
             (2.545, 0.357, -0.328, 0.286), (2.670, 0.351, -0.325, 0.302), (2.800, 0.345, -0.314, 0.312), (2.930, 0.338, -0.284, 0.314),
             (3.055, 0.332, -0.232, 0.302), (3.150, 0.332, -0.176, 0.276), (3.210, 0.328, -0.134, 0.248), (3.255, 0.310, -0.104, 0.222),
             (3.290, 0.268, -0.080, 0.196), (3.318, 0.200, -0.060, 0.168), (3.332, 0.140, -0.040, 0.140)]


# ---------------------------------------------------------------- the R15 rig (kit/rig15.py), in the A-pose above

on_arm = lambda d: tuple(s + a * d for s, a in zip(SHOULDER, ARM))
RIG = {
    "joints": {"LowerTorso": (0, 0.0, 2.00), "UpperTorso": (0, 0.0, 2.36), "Head": (0, 0.0, 3.40),
               "UpperArm": SHOULDER, "LowerArm": on_arm(0.52), "Hand": on_arm(1.02),
               "UpperLeg": (0.212, 0.0, 1.86), "LowerLeg": (0.284, 0.07, 1.08), "Foot": (0.334, 0.12, 0.42)},
    "poses": {"step": {"LeftUpperLeg": (-50, 0, 0), "LeftLowerLeg": (45, 0, 0), "RightUpperLeg": (32, 0, 0), "RightLowerLeg": (25, 0, 0),
                       "LeftUpperArm": (32, 0, 0), "RightUpperArm": (-32, 0, 0)},
              "run": {"LeftUpperLeg": (-90, 0, 0), "LeftLowerLeg": (100, 0, 0), "RightUpperLeg": (45, 0, 0), "RightLowerLeg": (80, 0, 0),
                      "LeftUpperArm": (45, 0, 0), "RightUpperArm": (-45, 0, 0), "UpperTorso": (-8, 0, 0)}},
    "arm_turn": 15,                              # leaves them 22 degrees out; the build prints how close they come to his body
    "points": {"HatAttachment": ("Head", (0, 0.0, 5.50)), "GripAttachment": ("Hand", (1.23, 0.24, 1.74)),
               "ShoulderAttachment": ("UpperArm", (0.46, 0.12, 3.14)),
               "BodyBackAttachment": ("UpperTorso", (0, 0.313, 2.90))},     # where his back is upright
    "root": {"size": [2.0, 2.0, 1.0], "centre": [0, 2.86, 0]},              # Roblox studs, HumanoidRootPart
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

        if (lo[2] + hi[2]) / 2 > 3.62:
            kind = "head"                        # hair and all, turning in the collar
            put(Head=1)
        elif hi[2] < 0.60:
            kind = "shoe"
            put(Foot=1)
        elif along[v].max() > 1.35 and lo[0] > 0.70:
            kind = "hand"
            hand = ramp(along[v], 0.99, 1.14)
            put(LowerArm=1 - hand, Hand=hand)
        elif along[v].max() > 0.80 and lo[0] > 0.15 and lo[2] > 1.80:
            kind = "sleeve"
            fore = ramp(along[v], 0.36, 0.68)
            put(UpperArm=1 - fore, LowerArm=fore)
        elif lo[2] < 0.60:
            kind = "trousers"
            leg, shin = 1 - ramp(p[:, 2], 1.68, 2.04), 1 - ramp(p[:, 2], 0.93, 1.23)
            put(LowerTorso=1 - leg, UpperLeg=leg * (1 - shin), LowerLeg=leg * shin)
        else:
            kind = "waistcoat and shirt"         # everything on the chest bends the same way, so nothing slides apart
            z = p[:, 2] if (hi - lo).max() > 0.40 else np.full(len(p), p[:, 2].mean())      # a button stays stiff
            low = 0.95 * (1 - ramp(z, 2.24, 2.66))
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

    skull = stack([(3.472, 0, 0.100, -0.310, -0.080), (3.520, 0, 0.185, -0.378, -0.010), (3.568, 0, 0.240, -0.424, 0.050), (3.616, 0, 0.288, -0.460, 0.110),
                   (3.712, 0, 0.358, -0.506, 0.215), (3.808, 0, 0.406, -0.526, 0.300), (3.904, 0, 0.437, -0.524, 0.360), (4.050, 0, 0.457, -0.514, 0.420),
                   (4.190, 0, 0.467, -0.500, 0.455), (4.500, 0, 0.469, -0.466, 0.480), (4.670, 0, 0.456, -0.418, 0.465), (4.780, 0, 0.434, -0.360, 0.440),
                   (4.880, 0, 0.400, -0.290, 0.400), (4.980, 0, 0.330, -0.200, 0.320), (5.060, 0, 0.220, -0.090, 0.210)], p=2.08)
    neck = sm.Cone((0, 0.022, 3.00), (0, -0.005, 3.62), 0.130, 0.130)
    skull_f = Field(lambda P: smin(skull(P), neck(P), 0.045), (-0.56, -0.62, 2.90), (0.56, 0.58, 5.16))
    head = quads("Head", skull_f, 900, SKIN, h=0.026)

    def on(field, X, Z, lo=-1.2, hi=0.2):
        """Where a shape is, straight behind points of the front view."""
        X, Z = np.atleast_1d(np.asarray(X, float)), np.atleast_1d(np.asarray(Z, float))
        ys = np.linspace(lo, hi, 141)
        P = np.stack([np.repeat(X, 141), np.tile(ys, len(X)), np.repeat(Z, 141)], 1)
        i = np.argmax((field(P) < 0).reshape(len(X), 141), axis=1)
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
        """Points on his face as seen from the front, lifted off the skin."""
        Q = on(skull_f, X, Z)
        return Q + out_of(skull_f, Q) * np.reshape(lift, (-1, 1))

    ear_c, ear_n = np.array((0.584, 0.300, 4.050)), np.array((0.76, -0.65, 0.03))
    ear = sm.Ellipsoid(ear_c, (0.118, 0.250, 0.254), axis=(0.03, 0.07, 1), side=ear_n)
    dish = sm.Ellipsoid(ear_c + ear_n * 0.176 + np.array((0.010, 0.010, 0.012)), (0.132, 0.172, 0.180), axis=(0.03, 0.07, 1), side=ear_n)
    ear_f = Field(lambda P: smax(ear(P), -dish(P), 0.045), (0.32, 0.02, 3.74), (0.88, 0.60, 4.36), sym=False)
    both(cull(quads("Ear", ear_f, 280, SKIN, h=0.018, tries=2), (skull_f, 0.03)))

    # ------------------------------------------------------------ hair: soft puffs grown together, and one big puff on top

    mass = stack([(3.572, 0, 0.060, 0.170, 0.196), (3.616, 0, 0.170, 0.120, 0.250), (3.712, 0, 0.298, 0.080, 0.424), (3.808, 0, 0.362, 0.040, 0.556),
                  (3.904, 0, 0.410, 0.000, 0.654), (4.000, 0, 0.450, -0.060, 0.700), (4.096, 0, 0.490, -0.140, 0.742), (4.190, 0, 0.525, -0.260, 0.765),
                  (4.300, 0, 0.568, -0.370, 0.780), (4.450, 0, 0.612, -0.440, 0.790), (4.600, 0, 0.630, -0.440, 0.780), (4.750, 0, 0.620, -0.420, 0.730),
                  (4.900, 0, 0.570, -0.392, 0.660), (5.050, 0, 0.460, -0.320, 0.620), (5.150, 0, 0.300, -0.120, 0.460)], p=2.05, k=0.03)
    puffs = [sm.Ellipsoid((0.485, 0.318, 5.060), (0.318, 0.462, 0.300), axis=(0, -0.20, 0.98)),              # his left, upper
             sm.Ellipsoid((0.410, 0.460, 4.545), (0.335, 0.500, 0.330)),                                     # his left, lower
             sm.Ellipsoid((-0.385, 0.330, 4.760), (0.362, 0.460, 0.362)),                                    # his right, upper
             sm.Ellipsoid((-0.360, 0.460, 4.470), (0.340, 0.460, 0.290)),                                    # his right, lower
             sm.Ellipsoid((0.000, 0.592, 4.540), (0.590, 0.425, 0.410)),                                     # the back of his head
             sm.Ellipsoid((-0.050, 0.340, 4.820), (0.480, 0.400, 0.425))]                                    # the back, on top

    # where he has no hair, seen from his left side (y, z): his face, down to the sideburn, round the ear and the jaw
    BARE = np.array([(-2.0, 3.0), (0.165, 3.0), (0.165, 3.56), (0.180, 3.79), (0.240, 3.88), (0.300, 3.98), (0.300, 4.14), (0.240, 4.235), (0.175, 4.215),
                     (0.120, 4.070), (0.070, 4.020), (0.028, 4.055), (0.008, 4.170), (0.014, 4.380), (-0.008, 4.500), (-0.088, 4.600), (-0.165, 4.668),
                     (-0.226, 4.730), (-0.278, 4.788), (-0.328, 4.842), (-0.392, 4.880), (-2.0, 4.95)])

    def bare(P):
        """Distance into the bare area: positive on his face, negative where hair may grow."""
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

    def hair_fn(P):
        d = mass(P)
        for puff in puffs[4:]:                   # the back is one smooth mass, with the side puffs creased onto it
            d = smin(d, puff(P), 0.07)
        for puff, k in zip(puffs[:4], (0.105, 0.09, 0.09, 0.09)):
            d = smin(d, puff(P), k)
        return smax(d, bare(P), 0.060)

    hair_f = Field(hair_fn, (-0.86, -0.56, 3.48), (0.90, 1.14, 5.44), sym=False)
    hair = quads("Hair", hair_f, 2350, HAIR, h=0.026)
    quiff_f = Field(sm.Ellipsoid((0.052, -0.088, 5.232), (0.498, 0.448, 0.368), axis=(-0.30, -0.42, 0.86), side=(0.94, 0, 0.34)),
                    (-0.56, -0.62, 4.74), (0.66, 0.44, 5.72), sym=False)
    quiff = quads("Quiff", quiff_f, 460, HAIR, h=0.030, tries=2)

    # ------------------------------------------------------------ face

    nose = sm.Ellipsoid((0, -0.592, 4.050), (0.121, 0.158, 0.134), axis=(0, 0.06, 1))
    nose_f = Field(nose, (-0.2, -0.80, 3.86), (0.2, -0.34, 4.24))
    parts.append(cull(quads("Nose", nose_f, 170, NOSE, h=0.017, tries=2), (skull_f, 0.02)))

    EYE = (0.196, 4.292, 0.151, 0.239)           # across, up, half width, half height, as seen from the front

    def bulge(X, Z):
        r2 = ((np.abs(X) - EYE[0]) / EYE[2]) ** 2 + ((Z - EYE[1]) / EYE[3]) ** 2
        return 0.052 * np.sqrt(np.clip(1.02 - r2, 0, 1))

    def disc(name, cx, cz, rx, rz, segs, rims, mat, base=None):
        """An oval patch on the face: rims are (share of its radius, lift), from the buried edge to the middle."""
        a = np.linspace(0, 2 * math.pi, segs, endpoint=False)
        base = base or (lambda X, Z: np.zeros(len(X)))
        rings = []
        for k, lift in rims:
            X, Z = cx + rx * k * np.cos(a), cz + rz * k * np.sin(a)
            rings.append([Vector(q) for q in face(X, Z, base(X, Z) + lift)])
        X, Z = np.array([cx]), np.array([cz])
        return ds.loft(name, rings, [mat] * (len(rings) - 1), start=None, end=Vector(face(X, Z, base(X, Z) + rims[-1][1])[0]))

    both(disc("Eye", *EYE, 28, [(1.02, -0.022), (1.0, 0.0), (0.95, 0.0), (0.85, 0.0), (0.68, 0.0), (0.45, 0.0), (0.22, 0.0)], WHITE, bulge))
    both(disc("Pupil", 0.136, 4.284, 0.072, 0.131, 20, [(1.02, -0.007), (0.96, 0.006), (0.62, 0.007), (0.30, 0.007)], PUPIL, bulge))
    for x in (-0.118, 0.140):
        parts.append(disc("Glint", x, 4.346, 0.021, 0.035, 12, [(1.02, 0.002), (0.94, 0.0105), (0.5, 0.0115)], WHITE, bulge))

    brow = [(0.104, 4.722), (0.134, 4.664), (0.190, 4.614), (0.254, 4.582), (0.312, 4.566)]
    pts = face([p[0] for p in brow], [p[1] for p in brow], 0.010)
    both(tube("Brow", pts, [0.034, 0.038, 0.038, 0.035, 0.030], (0, 1, 0.2), 10, per=2, mat=BROW, flat=0.80))

    def patch(name, xs, top, low, rows, edge, mid, mat):
        """A sheet on the face between two curves, its rim tucked under the skin and its middle a little puffed."""
        xs = np.asarray(xs, float)
        t = np.linspace(0, 1, rows)
        X = np.repeat(np.r_[xs[0] - 0.003, xs, xs[-1] + 0.003], rows + 2)
        T, B = top(np.clip(X, xs[0], xs[-1])), low(np.clip(X, xs[0], xs[-1]))
        s = np.tile(np.r_[0, t, 1], len(xs) + 2)
        rim = np.tile(np.r_[0.003, np.zeros(rows), -0.003], len(xs) + 2)
        side = np.clip(1 - np.abs(X) / xs[-1], 0, 1)
        puff = np.sqrt(np.clip(4 * s * (1 - s), 0, 1)) * np.clip(side / 0.18, 0, 1) ** 0.5
        i = np.repeat(np.arange(len(xs) + 2), rows + 2)
        j = np.tile(np.arange(rows + 2), len(xs) + 2)
        buried = (i == 0) | (i == len(xs) + 1) | (j == 0) | (j == rows + 1)
        Q = face(X, T + (B - T) * s + rim, np.where(buried, -0.016, edge + (mid - edge) * puff))
        bm = bmesh.new()
        vs = [bm.verts.new(q) for q in Q]
        w = rows + 2
        for a in range(len(xs) + 1):
            for b in range(w - 1):
                bm.faces.new((vs[a * w + b], vs[a * w + b + 1], vs[(a + 1) * w + b + 1], vs[(a + 1) * w + b])).material_index = mat
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        obj = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(obj)
        return obj

    def even(half):
        """A curve given for his left, the same on his right."""
        f = pchip(*zip(*half))
        return lambda X: f(np.abs(X))

    lip_top = even([(0, 3.850), (0.100, 3.860), (0.200, 3.890), (0.250, 3.912), (0.272, 3.914), (0.290, 3.890)])
    lip_low = even([(0, 3.642), (0.100, 3.655), (0.170, 3.690), (0.225, 3.738), (0.262, 3.795), (0.282, 3.845), (0.290, 3.872)])
    bite_top = even([(0, 3.840), (0.100, 3.850), (0.200, 3.879), (0.240, 3.895), (0.252, 3.893), (0.262, 3.876)])
    bite_mid = even([(0, 3.742), (0.100, 3.748), (0.170, 3.764), (0.225, 3.790), (0.250, 3.822), (0.262, 3.856)])
    bite_low = even([(0, 3.662), (0.080, 3.670), (0.150, 3.698), (0.195, 3.732), (0.222, 3.768)])
    spread = lambda w, n: w * np.sin(np.linspace(-math.pi / 2, math.pi / 2, n))                # closer together at the corners
    parts.append(patch("Mouth", spread(0.290, 25), lip_top, lip_low, 5, 0.004, 0.005, MOUTH))
    parts.append(patch("TeethTop", spread(0.262, 23), bite_top, lambda X: bite_mid(X) + 0.0035, 5, 0.008, 0.019, TEETH))
    parts.append(patch("TeethLow", spread(0.222, 21), lambda X: bite_mid(X) - 0.0035, bite_low, 5, 0.008, 0.017, TEETH))

    for x, z in ((0.352, 4.066), (0.304, 4.008), (0.394, 4.012), (0.350, 3.960)):              # freckles, round on the cheek
        c = on(skull_f, x, z)[0]
        n = Vector(out_of(skull_f, c[None])[0])
        u = Vector((0, 0, 1)).cross(n).normalized()
        v = n.cross(u)
        rings = []
        for k, lift in ((1.02, -0.006), (0.92, 0.005), (0.45, 0.007)):
            ring = np.array([Vector(c) + (u * math.cos(2 * math.pi * i / 10) + v * 1.12 * math.sin(2 * math.pi * i / 10)) * 0.025 * k for i in range(10)])
            ring = skull_f.project(ring, 3)
            rings.append([Vector(q) for q in ring + out_of(skull_f, ring) * lift])
        both(ds.loft("Freckle", rings, [FRECKLE] * 2, start=None, end=Vector(c) + n * 0.007))

    # ------------------------------------------------------------ the waistcoat: rings round him, from a pointed hem to the shoulders

    cols = list(zip(*VEST_ROWS))
    v_w, v_f, v_b = (pchip(cols[0], c) for c in cols[1:])
    boxy = pchip([2.05, 2.55, 2.95, 3.34], [2.40, 2.50, 3.30, 3.30])
    boxy_back = pchip([2.05, 2.50, 2.80, 3.20, 3.34], [2.40, 2.60, 5.00, 5.50, 3.60])

    def hem(x, back):
        """The lower edge: a notch in the middle of the front and a point on each side of it."""
        if back:
            return 2.185 - 0.03 * (1 - min(abs(x) / 0.4, 1) ** 2)
        return float(np.interp(abs(x), [0, 0.010, 0.118, 0.142, 0.412], [2.232, 2.224, 2.100, 2.098, 2.185]))

    def vest_at(ang, z, k=1.0):
        w, f, b, q = float(v_w(z)) * k, float(v_f(z)), float(v_b(z)), float((boxy_back if abs(ang) > 90 else boxy)(z))
        c, h = (f + b) / 2, (b - f) / 2 * k
        s, co = math.sin(math.radians(ang)), math.cos(math.radians(ang))
        return Vector((w * math.copysign(abs(s) ** (2 / q), s), c - h * math.copysign(abs(co) ** (2 / q), co), z))

    half = [0, 5, 10.5, 16, 22, 29, 37, 45, 54, 64, 76, 90, 104, 118, 132, 146, 159, 170]
    angs = half + [180] + [-v for v in half[:0:-1]]
    flat_z = [2.30, 2.40, 2.50, 2.60, 2.70, 2.80, 2.90, 2.99, 3.07, 3.14, 3.195, 3.235, 3.268, 3.296, 3.318]
    base = [vest_at(v, hem(vest_at(v, 2.17).x, abs(v) > 90)) for v in angs]
    rows = []
    for k, up in ((0.90, 0.100), (0.940, 0.012), (0.972, -0.004)):       # the hem turns under
        rows.append([Vector((p.x * k, (p.y + 0.01) * k - 0.01, p.z + up)) for p in base])
    rows.append([p + Vector((0, 0, 0.014)) for p in base])
    rows += [[vest_at(v, z) for v in angs] for z in flat_z]
    parts.append(ds.loft("Vest", rows, [VEST] * (len(rows) - 1), start=None, end=(0, 0.05, 3.332)))

    def vest_fn(P):
        z = np.clip(P[:, 2], 2.09, 3.33)
        w, f, b = v_w(z), v_f(z), v_b(z)
        x, y = P[:, 0], P[:, 1] - (f + b) / 2
        q = np.where(y > 0, boxy_back(z), boxy(z))
        r = np.maximum((np.abs(x / w) ** q + np.abs(y * 2 / (b - f)) ** q) ** (1 / q), 1e-3)
        return np.maximum.reduce([np.maximum(np.hypot(x, y), 1e-3) * (1 - 1 / r), P[:, 2] - 3.33, 2.10 - P[:, 2]])

    vest_f = Field(vest_fn, *nowhere)

    def chest(x, z):
        """A point on his front and the way out of it."""
        q = on(vest_f, x, z)
        return Vector(q[0]), Vector(out_of(vest_f, q)[0])

    for i, z in enumerate((2.600, 2.360)):
        c, n = chest(0, z)
        up = Vector((1, 0, 0)).cross(n).normalized()
        prof = [(0.060, -0.02), (0.069, 0.010), (0.070, 0.025), (0.061, 0.040), (0.039, 0.050), (0.018, 0.054)]
        parts.append(ds.loft(f"Button{i}", [ds.ellipse_ring(c + n * h, (1, 0, 0), up, r, r, 18) for r, h in prof], [GOLD] * 5, start=None, end=c + n * 0.055))

    # the badge, on his left
    c, n = chest(0.204, 2.824)
    u = Vector((0, 0, 1)).cross(n).normalized()
    u = u if u.x > 0 else -u
    v = n.cross(u)
    v = v if v.z > 0 else -v
    rows = []
    for grow, h in ((0.0, -0.045), (0.0, 0.020), (-0.005, 0.028), (-0.013, 0.032)):
        ring = []
        for cx, cy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
            for t in (0, 30, 60, 90):
                r = 0.030 + grow
                ring.append(c + n * h + u * (cx * 0.084 + r * math.cos(math.radians(a0 + t))) + v * (cy * 0.042 + r * math.sin(math.radians(a0 + t))))
        rows.append(ring)
    parts.append(ds.loft("Badge", rows, [GOLD] * 3, start=None, end=c + n * 0.032))

    # ------------------------------------------------------------ shirt collar and bow tie

    tops = [(0.006, -0.176, 3.318), (0.070, -0.140, 3.374), (0.122, -0.085, 3.414), (0.150, 0.000, 3.434), (0.136, 0.082, 3.444), (0.076, 0.136, 3.450), (0.0, 0.152, 3.451)]
    lows = [(0.116, -0.230, 3.205), (0.182, -0.194, 3.238), (0.214, -0.126, 3.282), (0.222, 0.000, 3.310), (0.200, 0.110, 3.314), (0.126, 0.180, 3.304), (0.0, 0.202, 3.298)]
    flap = []
    for t, b in zip(ds.spline(tops, 3), ds.spline(lows, 3)):
        outward = Vector((t.x + b.x, t.y + b.y - 0.02, 0.30)).normalized()
        m = (t + b) / 2 + outward * 0.014
        flap.append([t - outward * 0.030, t + outward * 0.012, m + outward * 0.014, b + outward * 0.020, b + outward * 0.004 - Vector((0, 0, 0.012)), b - outward * 0.050])
    both(ds.loft("Collar", flap, [SHIRT] * (len(flap) - 1), end=None))

    rows = []
    for x, h, d, z in ((0.020, 0.052, 0.044, 3.224), (0.052, 0.062, 0.047, 3.222), (0.080, 0.090, 0.058, 3.218), (0.112, 0.121, 0.068, 3.214),
                       (0.148, 0.141, 0.074, 3.211), (0.184, 0.149, 0.074, 3.209), (0.211, 0.142, 0.066, 3.208), (0.231, 0.118, 0.052, 3.207), (0.241, 0.078, 0.031, 3.206)):
        c = Vector((x, -0.276 + 0.90 * x * x, z))
        ring = []
        for i in range(18):
            t = 2 * math.pi * i / 18
            ca, sa = math.cos(t), math.sin(t)
            ring.append(c + Vector((0, -d * math.copysign(abs(ca) ** 0.9, ca), h * math.copysign(abs(sa) ** 0.8, sa))))
        rows.append(ring)
    both(ds.loft("Bow", rows, [BOW] * 8, start=None, end=(0.244, -0.222, 3.206)))
    knot_f = Field(sm.Box((0, -0.286, 3.224), (0.060, 0.066, 0.096), rr=0.044, axis=(0, 0.10, 1)), (-0.12, -0.42, 3.08), (0.12, -0.14, 3.37))
    parts.append(quads("Knot", knot_f, 120, BOW, h=0.011, tries=2))

    # ------------------------------------------------------------ sleeves and hands

    s0, arm_v = np.array(SHOULDER), np.array(ARM) / np.linalg.norm(ARM)
    across = np.cross((0, 1, 0), arm_v)
    across = across / np.linalg.norm(across)
    back = np.cross(arm_v, across)

    def along(d, r, ry, segs=20):
        return ds.ellipse_ring(s0 + arm_v * d, -across, back if back[1] > 0 else -back, r, ry, segs)

    def hole(dx, dy, dz, r, ry):
        return ds.ellipse_ring(s0 + np.array((dx, dy, dz)), (0, 0, 1), (0, 1, 0), r, ry, 20)

    tube_ = [(0.300, 0.150, 0.178), (0.440, 0.148, 0.175), (0.520, 0.147, 0.173), (0.660, 0.147, 0.172), (0.830, 0.149, 0.173)]
    hem_ = [(0.968, 0.158, 0.182), (1.000, 0.157, 0.181), (1.009, 0.149, 0.173), (0.940, 0.122, 0.146)]
    rows = [hole(-0.135, -0.025, 0.010, 0.160, 0.112), hole(-0.080, -0.015, 0.015, 0.218, 0.152), hole(-0.045, -0.008, 0.022, 0.240, 0.172),
            hole(-0.017, -0.001, 0.025, 0.247, 0.182), ds.ellipse_ring(s0 + arm_v * 0.16, (0.447, 0, 0.894), (0, 1, 0), 0.178, 0.181, 20)]
    rows += [along(*r) for r in tube_ + hem_]
    both(ds.loft("Sleeve", rows, [SHIRT] * (len(rows) - 1), start=tuple(s0 + np.array((-0.155, -0.025, 0.010))), end=None))

    # the teller's hand, a little larger: her wrist and his are the fixed points
    G, wrist = 1.07, s0 + arm_v * 1.02
    at = lambda p: wrist + np.array((-0.016, 0, -0.020)) + (np.array(p) - np.array((0.993, 0.092, 2.006))) * G
    limb = [(sm.Cone(s0 + arm_v * 0.88, wrist, 0.110, 0.122, flat=1.18), 0.0),
            (sm.Cone(at((1.011, 0.092, 1.982)), at((1.160, 0.100, 1.850)), 0.120, 0.186, flat=1.32), 0.05),
            (sm.Ellipsoid(at((1.222, 0.108, 1.775)), (0.182, 0.265, 0.230), axis=(0.42, 0, -0.91), side=(0.91, 0, 0.42)), 0.06)]
    fingers = [((1.205, -0.052, 1.700), (1.216, -0.062, 1.428), 0.088, 0.084), ((1.285, 0.118, 1.690), (1.292, 0.124, 1.412), 0.088, 0.084),
               ((1.345, 0.280, 1.700), (1.380, 0.298, 1.488), 0.083, 0.079)]
    fingers = [sm.Cone(at(p), at(q), a * G, b * G) for p, q, a, b in fingers]
    thumb = [sm.Cone(at((1.055, -0.020, 1.870)), at((0.972, -0.128, 1.735)), 0.108 * G, 0.092 * G),
             sm.Cone(at((0.972, -0.128, 1.735)), at((0.955, -0.164, 1.606)), 0.092 * G, 0.084 * G)]

    def hand_fn(P):
        d = None
        for shape, k in limb:
            d = shape(P) if d is None else smin(d, shape(P), max(k, 1e-3))
        f = np.full(len(P), 10.0)
        for finger in fingers:
            f = smin(f, finger(P), 0.004)
        return smin(smin(d, f, 0.030), smin(thumb[0](P), thumb[1](P), 0.03), 0.042)

    hand = quads("Hand", Field(hand_fn, (0.72, -0.24, 1.40), (1.58, 0.64, 2.42), sym=False), 900, SKIN, h=0.015, tries=5)
    cull(hand, (Field(lambda P: (P - s0) @ arm_v - 0.945, *nowhere, sym=False), 0.0))
    both(hand)

    # ------------------------------------------------------------ trousers and shoes

    hips = stack([(1.850, 0, 0.400, -0.255, 0.268), (1.900, 0, 0.412, -0.270, 0.276), (2.030, 0, 0.402, -0.298, 0.282), (2.180, 0, 0.380, -0.304, 0.280),
                  (2.330, 0, 0.352, -0.296, 0.262)], p=2.35, k=0.05)
    leg = stack([(0.270, 0.336, 0.226, -0.118, 0.378), (0.500, 0.328, 0.221, -0.130, 0.368), (1.000, 0.290, 0.208, -0.164, 0.310), (1.390, 0.257, 0.201, -0.196, 0.284),
                 (1.780, 0.222, 0.190, -0.246, 0.276), (1.950, 0.207, 0.196, -0.272, 0.278), (2.100, 0.200, 0.196, -0.285, 0.276)], p=2.3)
    hem_z = lambda P: 0.322 + 0.075 * np.clip((np.abs(P[:, 0]) - 0.13) / 0.34, 0, 1)
    trousers_f = Field(lambda P: smax(smin(hips(P), leg(P), 0.024), hem_z(P) - P[:, 2], 0.030), (-0.66, -0.42, 0.24), (0.66, 0.48, 2.40))
    trousers = quads("Trousers", trousers_f, 900, TROUSERS, h=0.022)

    turn = math.radians(34)
    toe, side = np.array((math.sin(turn), -math.cos(turn), 0)), np.array((math.cos(turn), math.sin(turn), 0))
    centre, half_l, half_w = np.array((0.466, -0.028, 0.0)), 0.505, 0.268

    ankle = stack([(0.120, 0.338, 0.190, -0.070, 0.345), (0.280, 0.336, 0.200, -0.090, 0.352), (0.440, 0.330, 0.196, -0.100, 0.345)], p=2.3)

    def shoe_fn(P):                              # the shoe, and the part of it inside the trouser leg
        q = P - centre
        l, w, z = q @ toe / half_l, q @ side / half_w, P[:, 2] - 0.06
        top = np.interp(l, [-1, -0.55, -0.10, 0.25, 0.60, 1], [0.275, 0.285, 0.325, 0.345, 0.315, 0.290])
        up_, down = np.maximum(z, 0) / top, np.maximum(-z, 0) / 0.22
        r = np.maximum((np.abs(l) ** 2.6 + np.abs(w) ** 2.5 + up_ ** 2.3 + down ** 2.4) ** (1 / 2.4), 1e-3)
        rad = np.maximum(np.linalg.norm(np.stack([l * half_l, w * half_w, z]), axis=0), 1e-3)
        return smax(smin(rad * (1 - 1 / r), ankle(P), 0.045), -P[:, 2], 0.075)

    shoe_f = Field(shoe_fn, (0.02, -0.60, -0.06), (0.92, 0.54, 0.54), sym=False)
    shoe = quads("Shoe", shoe_f, 480, SHOE, h=0.018)

    # ------------------------------------------------------------ hide what is buried, then one mesh

    cull(head, (hair_f, 0.06), (quiff_f, 0.06), (Field(lambda P: P[:, 2] - 3.20, *nowhere), 0.0))
    cull(hair, (skull_f, 0.09), (quiff_f, 0.06))
    cull(quiff, (hair_f, 0.05), (skull_f, 0.06))
    for o in parts:
        if o.name.startswith("Ear"):
            cull(o, (hair_f, 0.03))
    cull(trousers, (vest_f, 0.13), (shoe_f, 0.10))
    cull(shoe, (trousers_f, 0.09))
    parts.extend((head, hair, quiff, trousers))
    both(shoe)

    # how far the hands may come down: the arm turned about the shoulder
    arm_co = np.concatenate([sm._get_co(o) for o in parts if o.name in ("Hand", "Sleeve")])
    arm_co = arm_co[(arm_co - s0) @ arm_v > 0.45]
    for t in (12, 14, 15, 16, 20):
        a = math.radians(t)
        q = arm_co - s0
        q = np.stack([q[:, 0] * math.cos(a) + q[:, 2] * math.sin(a), q[:, 1], -q[:, 0] * math.sin(a) + q[:, 2] * math.cos(a)], 1) + s0
        print(f"[make] arm {37 - t} degrees out: {min(vest_f(q).min(), trousers_f(q).min()):.3f} studs clear")

    for o in parts:
        print(f"[make] {o.name}: {ds.tris(o)} triangles")
    mats = materials(ds)
    for o in parts:                              # joining keeps each face's slot only if every part has the slots
        ds.set_materials(o, mats)
    him = ds.join(parts, "Clerk")
    ds.smooth(him, 50)

    def detail(face_):
        """Texture space by what players look at: the face most, the soles least."""
        c_, m = face_.center, face_.material_index
        if m == SKIN and c_.z > 3.4 and c_.y < 0.1:
            return 1.5
        if m == VEST and abs(c_.x) < 0.24 and c_.y < 0 and c_.z > 2.2:
            return 1.9                           # the painted shirt front, for a clean edge
        if m in (WHITE, PUPIL, MOUTH, TEETH, GOLD, NOSE, BROW, BOW, FRECKLE):
            return 1.4
        if m == SKIN and abs(c_.x) > 0.70 and c_.z < 2.5:                       # a hand in three patches, so none can fold over itself
            if abs(c_.x) < 0.97 and c_.z < 1.97:
                return 0.92                      # the thumb
            return 0.93 if face_.normal.x * math.copysign(0.797, c_.x) + face_.normal.z * 0.603 > 0 else 0.9
        if c_.z < 0.03 and face_.normal.z < -0.8:
            return 0.25
        return 0.9

    ds.unwrap_weighted(him, detail, size=TEX_SIZE)
    return him


def materials(ds):
    """Flat colours with a soft painted shadow where shapes meet, in slot order."""
    def shaded(g, color, rough, shade, reach=0.16):
        ao = g.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 16
        ao.inputs["Distance"].default_value = reach
        dark = g.ramp(ao.outputs["AO"], [(0.0, "#ffffff"), (0.04, "#ffffff"), (0.14, shade), (1.0, "#ffffff")])
        return g.finish(g.mix(color, dark, 1.0, "MULTIPLY"), rough)

    def flat(name, color, rough, shade, reach=0.16):
        return shaded(ds.Graph(name), color, rough, shade, reach)

    # painted on the waistcoat: the shirt in its neckline
    vest = ds.Graph("Vest")
    side, front = vest.math("ABSOLUTE", vest.x), vest.math("LESS_THAN", vest.y, -0.02)
    low = vest.maprange(vest.z, 2.768, 3.064, 0.0, 0.146, clamp=False)
    high = vest.maprange(vest.z, 3.064, 3.280, 0.146, 0.178, clamp=False)
    edge = vest.mixf(low, high, vest.math("GREATER_THAN", vest.z, 3.064))
    shirt = vest.math("MULTIPLY", front, vest.maprange(vest.math("SUBTRACT", edge, side), -0.003, 0.003))
    shaded(vest, vest.mix("#103f29", "#f8f4f1", shirt), 0.85, "#8a9a92")

    skin = ds.Graph("Skin")
    bowl = [skin.maprange(v, c - r, c + r, -1.0, 1.0, clamp=False) for v, c, r in ((skin.math("ABSOLUTE", skin.x), 0.640, 0.120), (skin.y, 0.262, 0.120), (skin.z, 4.066, 0.165))]
    far = skin.math("ADD", skin.math("ADD", *(skin.math("MULTIPLY", v, v) for v in bowl[:2])), skin.math("MULTIPLY", bowl[2], bowl[2]))
    shaded(skin, skin.mix("#ffc695", "#f6b384", skin.maprange(far, 1.10, 0.30)), 0.85, "#f2b896", 0.09)

    # the hair: a touch lighter on top, darker at the nape
    hair = ds.Graph("Hair")
    tone = hair.mix("#c25408", "#e66c0a", hair.maprange(hair.z, 3.60, 4.70))
    shaded(hair, hair.mix(tone, "#f07a14", hair.maprange(hair.z, 4.90, 5.60)), 0.85, "#c98550", 0.22)

    # the shoe's sole: a thin dark line above it
    shoe = ds.Graph("Shoe")
    welt = shoe.maprange(shoe.math("ABSOLUTE", shoe.math("SUBTRACT", shoe.z, 0.088)), 0.011, 0.004)
    shaded(shoe, shoe.mix("#231a17", "#120d0b", welt), 0.60, "#8a8a90")

    return [skin.mat, flat("Nose", "#ff9a6c", 0.80, "#f09a78", 0.11), flat("White", "#fdf9f6", 0.35, "#e4d8d2", 0.05),
            flat("Pupil", "#2c1a10", 0.35, "#ffffff", 0.02), flat("Mouth", "#ad3a30", 0.70, "#ffffff", 0.02), hair.mat, vest.mat,
            flat("Shirt", "#f8f4f1", 0.85, "#cfc4c2"), flat("Trousers", "#3c3835", 0.85, "#8c8684"), shoe.mat, flat("Gold", "#efb034", 0.35, "#c98a34"),
            flat("Bow", "#184330", 0.80, "#6f8a7c", 0.10), flat("Brow", "#d45e08", 0.80, "#ffffff", 0.02), flat("Freckle", "#b9500f", 0.85, "#ffffff", 0.02),
            flat("Teeth", "#fbf6f2", 0.40, "#d9cbc6", 0.03)]
