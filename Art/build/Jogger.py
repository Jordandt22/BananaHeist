"""The jogger, a bank customer: 5.64 studs to the top of her ponytail, facing -Y, in the reference's A-pose.

    py -3 Art/kit/make.py Jogger [--bake]

Measured from Vault/Reference Images/characters/civilian_jogger.png (125 pixels a stud, front, side and back view). Built
like the clerk: soft shapes are distance fields turned into even quads (kit/human.py), hard ones are lofts. Jacket and
sleeves are one skin, like the tall guard's shirt. Eyes, brows and mouth follow her face. Mirrored left to right, except
the ponytail, which sweeps to her left, and the glint in her eyes.
"""
import math

TEX_SIZE = 1024
PREVIEW_RES = (900, 1000)

(SKIN, NOSE, WHITE, PUPIL, LIP, TEETH, BROW, HAIR, BAND, JACKET, ZIP, LEGGINGS, SHOE, SOLE) = range(14)

ARM = (0.580, 0.008, -0.8146)                    # 35 degrees out from straight down
SHOULDER = (0.410, 0.100, 3.200)
CUFF, WRIST = 1.110, 1.100                       # how far down the arm the sleeve and the forearm end

SHOE_AT, TOE_OUT = (0.496, -0.096), 14           # the middle of her left shoe, and how far its toe turns out

# ---------------------------------------------------------------- the R15 rig (kit/rig15.py), in the A-pose above

on_arm = lambda d: tuple(s + a * d for s, a in zip(SHOULDER, ARM))
RIG = {
    "joints": {"LowerTorso": (0, 0.0, 2.08), "UpperTorso": (0, 0.0, 2.56), "Head": (0, 0.02, 3.52),
               "UpperArm": SHOULDER, "LowerArm": on_arm(0.58), "Hand": on_arm(WRIST),
               "UpperLeg": (0.300, 0.05, 1.92), "LowerLeg": (0.368, 0.12, 1.14), "Foot": (0.400, 0.11, 0.54)},
    # real moments of the clips she uses, 913402848 and 913376220 (kit/clips.json), and the scared crouch, in Blender's axes
    "poses": {"walk1": {"UpperTorso": (6, 1, -1), "LeftUpperArm": (-1, -7, -42), "LeftLowerArm": (-35, -1, 0), "RightUpperArm": (-11, 14, 28),
                       "RightLowerArm": (-41, 1, 2), "LeftUpperLeg": (-28, 4, 11), "LeftLowerLeg": (77, 4, -1), "LeftFoot": (1, 1, 0),
                       "RightUpperLeg": (-12, -2, -7), "RightLowerLeg": (17, 2, 4), "RightFoot": (-7, 0, 0)},
              "walk2": {"UpperTorso": (3, 5, -7), "LeftUpperArm": (-5, -32, -61), "LeftLowerArm": (-80, -3, -5), "LeftHand": (0, -19, 1),
                       "RightUpperArm": (8, -1, 6), "RightLowerArm": (-29, 1, 0), "RightHand": (-7, -11, -1), "LeftUpperLeg": (8, 4, 12),
                       "LeftLowerLeg": (17, -8, -2), "LeftFoot": (-22, -2, -17), "RightUpperLeg": (-42, 1, -8), "RightLowerLeg": (3, 5, -1),
                       "RightFoot": (6, -2, 2)},
              "run1": {"UpperTorso": (14, -3, 15), "LeftUpperArm": (51, -11, -20), "LeftLowerArm": (-64, -5, -6), "RightUpperArm": (-31, 27, 7),
                       "RightLowerArm": (-83, 6, 7), "LeftUpperLeg": (-55, -3, 8), "LeftLowerLeg": (127, -8, -4), "LeftFoot": (8, -8, 2),
                       "RightUpperLeg": (-1, -4, -4), "RightLowerLeg": (37, -2, 10), "RightFoot": (-5, 5, 7)},
              "run2": {"UpperTorso": (13, 11, -6), "LeftUpperArm": (-16, -25, -16), "LeftLowerArm": (-95, -8, -6), "LeftHand": (-14, -13, 2),
                       "RightUpperArm": (25, 4, 8), "RightLowerArm": (-69, 5, 6), "RightHand": (-41, 5, 4), "LeftUpperLeg": (-31, 6, 0),
                       "LeftLowerLeg": (50, 12, 3), "LeftFoot": (-28, -12, 1), "RightUpperLeg": (-60, 6, -9), "RightLowerLeg": (143, 6, 4),
                       "RightFoot": (12, 13, 3)},
              "run3": {"UpperTorso": (-2, 2, -16), "LeftUpperArm": (-17, -35, -23), "LeftLowerArm": (-108, -9, -6), "LeftHand": (0, -13, -18),
                       "RightUpperArm": (61, 12, -2), "RightLowerArm": (-86, 7, 6), "RightHand": (-14, 2, 16), "LeftUpperLeg": (12, -1, 4),
                       "LeftLowerLeg": (60, 6, -6), "LeftFoot": (31, 1, -1), "RightUpperLeg": (-57, 10, 3), "RightLowerLeg": (41, -1, -8),
                       "RightFoot": (-12, -7, -5)},
              "crouch": {"LowerTorso": (40, 0, 0), "Head": (-10, 0, 0), "LeftUpperArm": (-149, 13, 8), "RightUpperArm": (-149, -13, -8),
                       "LeftLowerArm": (-100, 0, 0), "RightLowerArm": (-100, 0, 0), "LeftUpperLeg": (-108, 0, 0), "LeftLowerLeg": (136, 0, 0),
                       "LeftFoot": (-68, 0, 0), "RightUpperLeg": (-108, 0, 0), "RightLowerLeg": (136, 0, 0), "RightFoot": (-68, 0, 0)}},
    "arm_turn": 10,                              # the build prints how close her hands come to her hips
    "points": {"HatAttachment": ("Head", (0, 0.10, 5.27)), "GripAttachment": ("Hand", (1.290, 0.10, 1.880)),
               "ShoulderAttachment": ("UpperArm", (0.500, 0.10, 3.340)),
               "BodyBackAttachment": ("UpperTorso", (0, 0.318, 3.150))},    # where her back is upright
    "root": {"size": [2.0, 2.0, 1.0], "centre": [0, 2.90, 0]},              # Roblox studs, HumanoidRootPart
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
    low = lambda z: 0.95 * (1 - ramp(z, 2.30, 2.82))                       # how much of the jacket goes with her hips
    found = {}

    for s in range(shell.max() + 1):
        v = np.where(shell == s)[0]
        p, lo, hi = P[v], P[v].min(0), P[v].max(0)

        def put(**weights):
            for n, w in weights.items():
                W[v, ix[n]] = w
                own[v, ix[n]] = 1

        if (lo[2] + hi[2]) / 2 > 3.66:
            kind = "head"                        # hair, band and ponytail too; the neck turns in the collar
            put(Head=1)
        elif hi[2] < 0.90:
            kind = "shoe"
            put(Foot=1)
        elif lo[0] < 0.10 and hi[0] > 0.90:
            kind = "jacket"
            # a sleeve moves with the arm, the body does not; in between, the weight spreads evenly over the cloth
            inward = -((p[:, 0] - SHOULDER[0]) * -ARM[2] + (p[:, 2] - SHOULDER[2]) * ARM[0])       # from the arm's axis towards her side
            sleeve = (along[v] > 0.24 + 0.20 * ramp(inward, -0.10, 0.14)) & (inward < 0.200)      # starts lower at the armpit, for raised arms
            body = (p[:, 0] < 0.26) | (inward > 0.275) & (p[:, 2] < 2.62)
            w = np.where(body, 0.0, np.where(sleeve, 1.0, 0.5))
            here = np.full(len(co), -1)
            here[v] = np.arange(len(v))
            t = tris[shell[tris[:, 0]] == s]
            e = here[np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])]
            e = np.concatenate([e, e[:, ::-1]])
            count = np.bincount(e[:, 0], minlength=len(v))
            for _ in range(600):
                mean = np.bincount(e[:, 0], w[e[:, 1]], len(v)) / np.maximum(count, 1)
                w = np.where(sleeve | body, w, mean)
            fore, hips = ramp(along[v], 0.45, 0.71), low(p[:, 2])
            put(UpperTorso=(1 - w) * (1 - hips), LowerTorso=(1 - w) * hips, UpperArm=w * (1 - fore), LowerArm=w * fore)
        elif along[v].max() > 1.30 and lo[0] > 0.70:
            kind = "hand"
            hand = ramp(along[v], 1.05, 1.21)
            put(LowerArm=1 - hand, Hand=hand)
        elif lo[2] < 0.80:
            kind = "leggings"
            leg, shin = 1 - ramp(p[:, 2], 1.72, 2.10), 1 - ramp(p[:, 2], 0.94, 1.34)
            foot = 0.9 - 0.9 * ramp(p[:, 2], 0.56, 0.72)                       # the end inside the shoe goes with the shoe
            put(LowerTorso=1 - leg, UpperLeg=leg * (1 - shin), LowerLeg=leg * shin * (1 - foot), Foot=foot)
            own[v, ix["Foot"]] = 0
        else:
            kind = "zip and collar"              # the zip bends as the jacket under it does, collar and pull stay stiff
            hips = low(p[:, 2]) if (hi - lo).max() > 0.60 else np.zeros(len(p))
            put(UpperTorso=1 - hips, LowerTorso=hips)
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

    skull_ = stack([(3.612, 0, 0.110, -0.365, -0.090), (3.640, 0, 0.205, -0.425, -0.010), (3.672, 0, 0.268, -0.455, 0.040), (3.712, 0, 0.330, -0.484, 0.095),
                    (3.792, 0, 0.424, -0.520, 0.180), (3.872, 0, 0.482, -0.538, 0.255), (3.952, 0, 0.514, -0.542, 0.325), (4.050, 0, 0.529, -0.538, 0.380),
                    (4.200, 0, 0.534, -0.530, 0.430), (4.350, 0, 0.534, -0.532, 0.460), (4.500, 0, 0.530, -0.528, 0.470), (4.650, 0, 0.520, -0.510, 0.470),
                    (4.750, 0, 0.504, -0.486, 0.455), (4.850, 0, 0.470, -0.448, 0.420), (4.950, 0, 0.410, -0.388, 0.370), (5.050, 0, 0.310, -0.300, 0.290),
                    (5.130, 0, 0.180, -0.170, 0.180)], p=2.10)
    muzzle = sm.Ellipsoid((0, -0.400, 3.955), (0.340, 0.196, 0.190))
    neck = sm.Cone((0, 0.040, 3.20), (0, 0.020, 3.74), 0.152, 0.152)
    skull_f = Field(lambda P: smin(smin(skull_(P), muzzle(P), 0.10), neck(P), 0.045), (-0.62, -0.70, 3.16), (0.62, 0.56, 5.22))
    head = quads("Head", skull_f, 850, SKIN, h=0.026)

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
        """Points on her face as seen from the front, lifted off the skin."""
        Q = on(skull_f, X, Z)
        return Q + out_of(skull_f, Q) * np.reshape(lift, (-1, 1))

    ear_c, ear_n = np.array((0.606, 0.318, 4.168)), np.array((0.76, -0.65, 0.03))
    ear = sm.Ellipsoid(ear_c, (0.110, 0.222, 0.232), axis=(0.03, 0.07, 1), side=ear_n)
    dish = sm.Ellipsoid(ear_c + ear_n * 0.164 + np.array((0.010, 0.010, 0.012)), (0.122, 0.150, 0.160), axis=(0.03, 0.07, 1), side=ear_n)
    ear_f = Field(lambda P: smax(ear(P), -dish(P), 0.045), (0.36, 0.06, 3.88), (0.86, 0.60, 4.46), sym=False)
    both(cull(quads("Ear", ear_f, 270, SKIN, h=0.018, tries=2), (skull_f, 0.03)))

    # ------------------------------------------------------------ hair: a smooth cap, a tie and the ponytail

    cap = stack([(3.725, 0, 0.120, 0.200, 0.262), (3.790, 0, 0.325, 0.110, 0.376), (3.872, 0, 0.450, 0.040, 0.504), (3.952, 0, 0.530, 0.000, 0.576),
                 (4.040, 0, 0.582, -0.040, 0.652), (4.110, 0, 0.608, -0.080, 0.704), (4.310, 0, 0.640, -0.250, 0.798), (4.550, 0, 0.644, -0.420, 0.852),
                 (4.750, 0, 0.630, -0.470, 0.852), (4.910, 0, 0.585, -0.470, 0.832), (4.990, 0, 0.542, -0.412, 0.796), (5.070, 0, 0.465, -0.330, 0.728),
                 (5.150, 0, 0.365, -0.225, 0.610), (5.230, 0, 0.235, -0.090, 0.400), (5.278, 0, 0.110, 0.050, 0.250)], p=2.05, k=0.03)

    # where she has no hair, seen from her left side (y, z): her face, down to the sideburn, round the ear and the jaw
    BARE = np.array([(-2.0, 3.0), (0.140, 3.0), (0.140, 3.700), (0.150, 3.780), (0.205, 3.870), (0.290, 3.960), (0.350, 4.050), (0.385, 4.150), (0.365, 4.240), (0.300, 4.290),
                     (0.220, 4.270), (0.165, 4.226), (0.118, 4.206), (0.080, 4.222), (0.058, 4.275), (0.062, 4.392), (0.070, 4.472),
                     (0.042, 4.592), (0.020, 4.704), (-0.050, 4.880), (-0.200, 4.975), (-0.350, 4.990), (-2.0, 5.0)])

    def bare(P):
        """Distance into the bare area: positive on her face, negative where hair may grow."""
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
        # close to her face the hair lies thin on it, thinnest at the tip of the sideburn
        thin = np.interp(P[:, 2], [4.02, 4.14, 4.30, 4.50, 4.70, 4.90], [0.500, 0.030, 0.052, 0.084, 0.120, 0.500]) + 0.7 * np.maximum(P[:, 1] - 0.15, 0)
        return smax(smax(cap(P), skull_(P) - thin, 0.030), bare(P), 0.040)

    hair_f = Field(hair_fn, (-0.72, -0.54, 3.66), (0.72, 0.92, 5.34))
    hair = quads("Hair", hair_f, 870, HAIR, h=0.026)

    tie_f = Field(sm.Ellipsoid((0, 0.605, 5.172), (0.278, 0.272, 0.172), axis=(0, 0.60, 0.80)), (-0.34, 0.28, 4.88), (0.34, 0.92, 5.46))
    tie = quads("Tie", tie_f, 260, BAND, h=0.026, tries=2)

    # the ponytail: up out of the tie, over to her left and down behind her shoulder, with the tip curling up and out
    TAIL = [(0.000, 0.600, 5.230, 0.190), (0.060, 0.700, 5.390, 0.212), (0.215, 0.880, 5.342, 0.282), (0.378, 1.008, 5.160, 0.376), (0.535, 1.066, 4.900, 0.418),
            (0.588, 1.085, 4.620, 0.404), (0.594, 1.048, 4.360, 0.350), (0.600, 1.010, 4.130, 0.278), (0.642, 1.034, 3.972, 0.226), (0.752, 1.150, 3.880, 0.180),
            (0.885, 1.285, 3.842, 0.143), (1.005, 1.398, 3.866, 0.112), (1.085, 1.470, 3.945, 0.080), (1.118, 1.498, 4.030, 0.050)]
    way = ds.spline([p[:3] for p in TAIL], 3)
    girth = pchip(range(len(TAIL)), [p[3] for p in TAIL])(np.linspace(0, len(TAIL) - 1, len(way)))
    links = [sm.Cone(a, b, ra, rb) for a, b, ra, rb in zip(way, way[1:], girth, girth[1:])]

    def tail_fn(P):
        d = links[0](P)
        for link in links[1:]:
            d = np.minimum(d, link(P))
        return d

    tail_f = Field(tail_fn, (-0.24, 0.36, 3.60), (1.22, 1.66, 5.74), sym=False)
    along_ = [(way[min(i + 1, len(way) - 1)] - way[max(i - 1, 0)]).normalized() for i in range(len(way))]
    u, rows = Vector((1, 0, 0)), []
    for i, (c, g) in enumerate(zip(way, girth)):
        t = sum((along_[min(max(i + k, 0), len(way) - 1)] * w for k, w in zip(range(-5, 6), (1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1))), Vector()).normalized()
        u = (u - t * u.dot(t)).normalized()
        rows.append(ds.ellipse_ring(c, u, t.cross(u), g, g, 20))
        if i == len(way) - 1:
            rows += [ds.ellipse_ring(c + t * g * math.sin(a), u, t.cross(u), g * math.cos(a), g * math.cos(a), 20) for a in (math.radians(32), math.radians(64))]
            tip = c + t * g
        if i:
            fold = min(min((Vector(b) - Vector(a)).dot(t) for a, b in zip(rows[i - 1], rows[i])), fold if i > 1 else 1.0)
    print(f"[make] ponytail rings stay {fold:.3f} studs clear of each other")
    tail = ds.loft("Ponytail", rows, [HAIR] * (len(rows) - 1), start=None, end=tip)

    # the headband: a soft strip round her head, high on the forehead and low at the back
    base_f = Field(lambda P: smin(skull_(P), cap(P), 0.05), *nowhere)
    round_ = [-30, 0, 30, 50, 70, 90, 110, 130, 150, 180, 210]              # level at the very front and back
    low_z = pchip(round_, [4.822, 4.870, 4.822, 4.765, 4.692, 4.600, 4.455, 4.275, 4.145, 4.110, 4.145])
    high_z = pchip(round_, [5.070, 5.094, 5.070, 5.040, 5.000, 4.935, 4.820, 4.645, 4.480, 4.418, 4.480])
    turns = np.linspace(0, 360, 44, endpoint=False)
    a_ = np.minimum(turns, 360 - turns)
    rows = []
    for s, lift in ((0.05, -0.110), (0.0, 0.004), (0.030, 0.026), (0.14, 0.043), (0.36, 0.051), (0.64, 0.051), (0.86, 0.043), (0.970, 0.026),
                    (1.0, 0.004), (0.96, -0.080)):
        z = low_z(a_) + (high_z(a_) - low_z(a_)) * s
        ray = np.stack([np.sin(np.radians(turns)), -np.cos(np.radians(turns)), np.zeros(44)], 1)
        a, b = np.zeros(44), np.full(44, 1.2)
        for _ in range(26):
            m = (a + b) / 2
            inside = base_f(np.array((0, 0.15, 0)) + ray * m[:, None] + np.stack([0 * z, 0 * z, z], 1)) < 0
            a, b = np.where(inside, m, a), np.where(inside, b, m)
        Q = np.array((0, 0.15, 0)) + ray * a[:, None] + np.stack([0 * z, 0 * z, z], 1)
        flatter = 1 - 0.5 * s * np.clip(1 - a_ / 65, 0, 1)                   # its upper edge lies flat on the hair at the front
        rows.append([Vector(q) for q in Q + out_of(base_f, Q) * (lift * flatter)[:, None]])
    parts.append(ds.loft("Headband", rows, [BAND] * (len(rows) - 1), start=None, end=None))

    # ------------------------------------------------------------ face

    nose = sm.Ellipsoid((0, -0.616, 4.124), (0.104, 0.100, 0.094))
    nose_f = Field(nose, (-0.18, -0.78, 3.98), (0.18, -0.42, 4.27))
    parts.append(cull(quads("Nose", nose_f, 170, NOSE, h=0.014, tries=2), (skull_f, 0.02)))

    EYE = (0.233, 4.368, 0.169, 0.236)           # across, up, half width, half height, as seen from the front

    def bulge(X, Z):
        r2 = ((np.abs(X) - EYE[0]) / EYE[2]) ** 2 + ((Z - EYE[1]) / EYE[3]) ** 2
        return 0.050 * np.sqrt(np.clip(1.02 - r2, 0, 1))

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

    both(disc("Eye", *EYE, 26, [(1.02, -0.022), (1.0, 0.0), (0.94, 0.0), (0.80, 0.0), (0.56, 0.0), (0.28, 0.0)], WHITE, bulge))
    both(disc("Pupil", 0.151, 4.356, 0.085, 0.146, 20, [(1.02, -0.007), (0.96, 0.006), (0.62, 0.007), (0.30, 0.007)], PUPIL, bulge))
    for x in (-0.134, 0.158):
        parts.append(disc("Glint", x, 4.432, 0.022, 0.033, 12, [(1.02, 0.002), (0.94, 0.0105), (0.5, 0.0115)], WHITE, bulge))

    brow = [(0.116, 4.630), (0.166, 4.692), (0.240, 4.726), (0.318, 4.714), (0.380, 4.662)]
    pts = face([p[0] for p in brow], [p[1] for p in brow], 0.008)
    both(tube("Brow", pts, [0.029, 0.042, 0.045, 0.038, 0.022], (0, 1, 0.2), 10, per=2, mat=BROW, flat=0.66))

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
        """A curve given for her left, the same on her right."""
        f = pchip(*zip(*half))
        return lambda X: f(np.abs(X))

    lip_top = even([(0, 3.916), (0.100, 3.924), (0.180, 3.945), (0.250, 3.982), (0.286, 4.010), (0.304, 4.004)])
    lip_low = even([(0, 3.758), (0.080, 3.764), (0.160, 3.794), (0.220, 3.846), (0.265, 3.906), (0.294, 3.968), (0.304, 3.996)])
    bite_top = even([(0, 3.907), (0.100, 3.915), (0.180, 3.936), (0.240, 3.966), (0.262, 3.976)])
    bite_low = even([(0, 3.768), (0.080, 3.775), (0.150, 3.806), (0.205, 3.862), (0.242, 3.925), (0.262, 3.968)])
    spread = lambda w, n: w * np.sin(np.linspace(-math.pi / 2, math.pi / 2, n))                # closer together at the corners
    parts.append(patch("Mouth", spread(0.304, 25), lip_top, lip_low, 5, 0.004, 0.005, LIP))
    parts.append(patch("Teeth", spread(0.262, 23), bite_top, bite_low, 6, 0.008, 0.020, TEETH))

    # ------------------------------------------------------------ the zip jacket: body and sleeves in one skin

    s0, arm_v = np.array(SHOULDER), np.array(ARM) / np.linalg.norm(ARM)
    at_arm = lambda d: s0 + arm_v * d
    body = stack([(2.140, 0, 0.536, -0.386, 0.406), (2.270, 0, 0.538, -0.390, 0.406), (2.350, 0, 0.522, -0.388, 0.393), (2.460, 0, 0.476, -0.372, 0.352),
                  (2.576, 0, 0.420, -0.346, 0.300), (2.680, 0, 0.388, -0.340, 0.268), (2.780, 0, 0.383, -0.344, 0.262), (2.900, 0, 0.394, -0.368, 0.276),
                  (3.000, 0, 0.402, -0.392, 0.298), (3.090, 0, 0.410, -0.382, 0.312), (3.200, 0, 0.420, -0.326, 0.318), (3.300, 0, 0.442, -0.264, 0.310),
                  (3.380, 0, 0.432, -0.220, 0.288), (3.430, 0, 0.384, -0.196, 0.266), (3.470, 0, 0.300, -0.175, 0.244), (3.496, 0, 0.215, -0.155, 0.224)], p=2.35, k=0.03)
    hem_z = lambda P: 2.244 + 0.030 * np.clip(np.abs(P[:, 0]) / 0.50, 0, 1) ** 2 + 0.018 * np.clip(P[:, 1] / 0.40, 0, 1)
    cuff_f = lambda P: (P - s0) @ arm_v - CUFF
    girth_ = pchip([0.0, 0.30, 0.60, 0.90, 1.04, 1.30], [0.152, 0.151, 0.156, 0.164, 0.171, 0.178])
    arm_x = np.cross((0, 1, 0), arm_v) / np.linalg.norm(np.cross((0, 1, 0), arm_v))
    arm_y = np.cross(arm_v, arm_x)

    def sleeve_fn(P):
        """A round bar down the arm, a little deeper than wide."""
        q = P - s0
        a = q @ arm_v
        return np.sqrt((q @ arm_x) ** 2 + (q @ arm_y / 1.19) ** 2 + np.minimum(a, 0) ** 2) - girth_(np.clip(a, 0, 1.3))

    jacket_f = Field(lambda P: smin(body(P), smax(sleeve_fn(P), (P - s0) @ arm_v - CUFF - 0.06, 0.030), 0.090), (-1.40, -0.48, 2.08), (1.40, 0.50, 3.56))
    jacket = quads("Jacket", jacket_f, 1700, JACKET, h=0.022)

    def rolled(obj, at_, out, reach, inward, profile):
        """Cuts cloth off flat at a plane and rolls its edge under: profile is (how far out along the cut, how far in)."""
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        near = [f for f in bm.faces if reach(f.calc_center_median())]
        geom = near + list({e for f in near for e in f.edges}) + list({v for f in near for v in f.verts})
        bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=at_, plane_no=out, clear_outer=True)
        rim = lambda: [e for e in bm.edges if e.is_boundary and all(abs((v.co - at_).dot(out)) < 1e-3 and reach(v.co) for v in e.verts)]
        bmesh.ops.remove_doubles(bm, verts=list({v for e in rim() for v in e.verts}), dist=0.024)
        edges = rim()
        home = {v: (v.co.copy(), inward(v.co)) for e in edges for v in e.verts}
        for far, deep in profile:
            new = bmesh.ops.extrude_edge_only(bm, edges=edges)["geom"]
            verts = [g for g in new if isinstance(g, bmesh.types.BMVert)]
            next_ = {}
            for v in verts:
                old = next(e.other_vert(v) for e in v.link_edges if e.other_vert(v) in home)
                next_[v] = home[old]
            for v, (c, way_) in next_.items():
                v.co = c + out * (far(c) if callable(far) else far) + way_ * deep
            home, edges = next_, [g for g in new if isinstance(g, bmesh.types.BMEdge)]
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        for f in bm.faces:
            f.material_index = JACKET
        bm.to_mesh(obj.data)
        bm.free()

    for hand_ in (1, -1):
        flip = Vector((hand_, 1, 1))
        root, along_ = Vector(s0) * flip, (Vector(arm_v) * flip).normalized()
        to_axis = lambda c, root=root, along_=along_: ((root + along_ * (c - root).dot(along_)) - c).normalized()
        rolled(jacket, root + along_ * (CUFF - 0.055), along_, lambda c, hand_=hand_: c.x * hand_ > 0.62, to_axis,
               [(0.020, -0.006), (0.038, -0.006), (0.050, 0.002), (0.055, 0.016), (0.050, 0.034), (0.028, 0.052)])
    drop = lambda k: lambda c: k * (2.310 - float(hem_z(np.array([c]))[0]))
    rolled(jacket, Vector((0, 0, 2.310)), Vector((0, 0, -1)), lambda c: abs(c.x) < 0.62 and c.z < 2.50, lambda c: Vector((-c.x, 0.01 - c.y, 0)).normalized(),
           [(drop(0.45), -0.001), (drop(0.74), 0.0), (drop(0.93), 0.006), (drop(1.0), 0.020), (drop(0.98), 0.042), (drop(0.70), 0.070)])
    body_f = Field(lambda P: smax(body(P), hem_z(P) - P[:, 2], 0.045), *nowhere)

    rows = []
    spots = np.r_[10.5, 11.5, 14, 19, 27, np.linspace(38, 180, 14)]
    for a in np.r_[spots, 360 - spots[-2::-1]]:
        out_ = Vector((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
        near = min(a, 360 - a) - 10.5                                        # degrees from the opening
        c = Vector((0.244 * out_.x, 0.032 + 0.220 * out_.y, 0))
        top = 3.612 + 0.16 * (c.y - 0.03) - 0.045 * (1 - min(near / 14, 1)) ** 2
        t = 0.026 * min(1, 0.55 + near / 4)                                  # half as thick at the very end
        c -= out_ * 0.026
        rows.append([c + out_ * dx + Vector((0, 0, z)) for dx, z in ((t, 3.36), (t, 3.42), (t, min(3.53, top - 0.050)), (t, top - 0.022), (t * 0.68, top - 0.005), (0, top),
                                                                     (-t * 0.68, top - 0.005), (-t, top - 0.022), (-t, min(3.50, top - 0.060)), (-t, 3.40))])
    collar = ds.loft("Collar", rows, [JACKET] * (len(rows) - 1))

    # the zip: a flat strip down the front, its slider at the collar and a big pull
    rows = []
    zs = [2.250, 2.262, 2.285, 2.34, 2.40, 2.46, 2.52, 2.58, 2.64, 2.70, 2.76, 2.82, 2.88, 2.94, 3.00, 3.06, 3.12, 3.18, 3.24, 3.30, 3.36]
    for i, z in enumerate(zs):
        X = np.array([-0.041, -0.038, -0.030, -0.012, 0.012, 0.030, 0.038, 0.041])
        lift = np.array([-0.014, 0.004, 0.013, 0.015, 0.015, 0.013, 0.004, -0.014])
        Q = on(body_f, X, np.full(8, max(z, 2.262)))
        Q = Q + out_of(body_f, Q) * np.where(i == 0, -0.014, lift)[:, None]
        rows.append(Q)
    bm = bmesh.new()
    vs = [[bm.verts.new(q) for q in row] for row in rows]
    for a, b in zip(vs, vs[1:]):
        for i in range(7):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i])).material_index = ZIP
    me = bpy.data.meshes.new("Zip")
    bm.to_mesh(me)
    bm.free()
    strip = bpy.data.objects.new("Zip", me)
    bpy.context.scene.collection.objects.link(strip)
    parts.append(strip)
    slider_f = Field(sm.Box((0, -0.176, 3.482), (0.047, 0.038, 0.056), rr=0.034, axis=(0, 0.10, 1)), (-0.10, -0.26, 3.38), (0.10, -0.08, 3.58))
    parts.append(quads("Slider", slider_f, 90, ZIP, h=0.010, tries=2))
    pull = sm.Box((0, -0.262, 3.346), (0.066, 0.052, 0.112), rr=0.042, axis=(0, -0.58, -0.815), taper=0.34)             # built thick, asked twice as thin
    pull_f = Field(lambda P: pull(P + np.outer((P - pull.c) @ pull.R[:, 1], pull.R[:, 1])), (-0.14, -0.40, 3.20), (0.14, -0.14, 3.50))
    parts.append(quads("Pull", pull_f, 130, ZIP, h=0.010, tries=2))

    # ------------------------------------------------------------ hands: the clerk's, whose arms hang the same way

    wrist = at_arm(WRIST)
    G = 1.06
    at = lambda p: wrist + np.array((-0.018, 0, 0.004)) + (np.array(p) - np.array((0.993, 0.092, 2.006))) * G
    limb = [(sm.Cone(at_arm(WRIST - 0.14), wrist, 0.140, 0.148, flat=1.18), 0.0),
            (sm.Cone(at((1.011, 0.092, 1.982)), at((1.160, 0.100, 1.850)), 0.148, 0.200, flat=1.28), 0.05),
            (sm.Ellipsoid(at((1.222, 0.108, 1.775)), np.array((0.182, 0.265, 0.230)) * G, axis=(0.42, 0, -0.91), side=(0.91, 0, 0.42)), 0.06)]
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

    lo_, hi_ = wrist + np.array((-0.28, -0.42, -0.82)), wrist + np.array((0.64, 0.46, 0.30))
    hand = quads("Hand", Field(hand_fn, lo_, hi_, sym=False), 760, SKIN, h=0.015, tries=5)
    cull(hand, (Field(lambda P: cuff_f(P) + 0.035, *nowhere, sym=False), 0.0))
    both(hand)

    # ------------------------------------------------------------ leggings

    hips = stack([(1.968, 0, 0.220, -0.150, 0.170), (2.000, 0, 0.360, -0.240, 0.260), (2.050, 0, 0.490, -0.318, 0.345), (2.110, 0, 0.543, -0.350, 0.386), (2.190, 0, 0.524, -0.358, 0.388),
                  (2.330, 0, 0.470, -0.340, 0.350), (2.440, 0, 0.420, -0.300, 0.300)], p=2.25, k=0.03)
    leg = stack([(0.560, 0.396, 0.176, -0.085, 0.336), (0.736, 0.393, 0.178, -0.112, 0.338), (0.848, 0.387, 0.193, -0.130, 0.346), (0.960, 0.382, 0.204, -0.148, 0.354),
                 (1.072, 0.376, 0.211, -0.168, 0.354), (1.184, 0.368, 0.211, -0.186, 0.338), (1.296, 0.360, 0.208, -0.208, 0.314), (1.408, 0.350, 0.207, -0.238, 0.290),
                 (1.520, 0.340, 0.215, -0.264, 0.278), (1.632, 0.332, 0.226, -0.290, 0.288), (1.744, 0.324, 0.240, -0.312, 0.312), (1.856, 0.316, 0.249, -0.328, 0.336),
                 (1.970, 0.308, 0.258, -0.334, 0.356), (2.100, 0.292, 0.255, -0.340, 0.372)], p=2.15)
    leggings_f = Field(lambda P: smin(hips(P), leg(P), 0.075), (-0.70, -0.44, 0.50), (0.70, 0.46, 2.50))
    leggings = quads("Leggings", leggings_f, 1000, LEGGINGS, h=0.024)

    # ------------------------------------------------------------ chunky trainers, in the shoe's own axes: across, back, up

    t_ = math.radians(TOE_OUT)
    toe, side = np.array((math.sin(t_), -math.cos(t_), 0)), np.array((math.cos(t_), math.sin(t_), 0))
    at_shoe = np.array((*SHOE_AT, 0.0))
    to_shoe = lambda P: np.stack([(P - at_shoe) @ side, -((P - at_shoe) @ toe), P[:, 2]], 1)
    from_shoe = lambda q: at_shoe + side * q[0] - toe * q[1] + np.array((0, 0, q[2]))

    upper = stack([(0.150, 0, 0.318, -0.585, 0.568), (0.270, 0, 0.320, -0.582, 0.566), (0.360, 0, 0.308, -0.540, 0.553), (0.430, -0.012, 0.286, -0.463, 0.540),
                   (0.490, -0.030, 0.258, -0.350, 0.528), (0.550, -0.046, 0.236, -0.250, 0.515), (0.600, -0.054, 0.222, -0.175, 0.490), (0.630, -0.056, 0.200, -0.120, 0.460)],
                  p=2.25, k=0.050)
    upper_fn = lambda P: upper(to_shoe(P))
    upper_f = Field(upper_fn, (0.02, -0.78, 0.10), (0.96, 0.56, 0.74), sym=False)
    shoe = [quads("Upper", upper_f, 420, SHOE, h=0.018)]

    t = np.linspace(0, 2 * math.pi, 28, endpoint=False)
    edge = lambda c: np.sign(c) * np.abs(c) ** (2 / 2.5)
    rim = np.stack([0.352 * edge(np.sin(t)) * (1 - 0.05 * edge(np.cos(t))), 0.614 * edge(np.cos(t))], 1)
    rows = []
    for inset, z in ((0.050, 0.0), (0.016, 0.010), (0.0, 0.042), (0.0, 0.172), (0.012, 0.203), (0.036, 0.219), (0.085, 0.222)):
        k = 1 - inset / np.linalg.norm(rim, axis=1)
        rows.append([Vector(from_shoe((x * f, y * f, z))) for (x, y), f in zip(rim, k)])
    shoe.append(ds.loft("Sole", rows, [SOLE] * (len(rows) - 1), end=None))

    turns = np.linspace(0, 2 * math.pi, 24, endpoint=False)
    rows = []
    for a in (-105, -65, -25, 15, 55, 95, 135):                              # the padded roll round her ankle, higher at the heel
        o, u = 0.056 * math.cos(math.radians(a)), 0.062 * math.sin(math.radians(a))
        rows.append([Vector((0.394 + (0.188 + o) * math.sin(t), 0.120 - (0.226 + o) * math.cos(t), 0.592 + u + 0.050 * max(0, -math.cos(t)) ** 1.5)) for t in turns])
    shoe.append(ds.loft("Roll", rows, [SHOE] * (len(rows) - 1), start=None, end=None))

    tongue_f = Field(lambda P: sm.Box((-0.042, 0.022, 0.682), (0.180, 0.106, 0.116), rr=0.086, axis=(0, 0.25, 1))(to_shoe(P)),
                     (0.20, -0.30, 0.50), (0.74, 0.16, 0.86), sym=False)
    shoe.append(quads("Tongue", tongue_f, 140, SHOE, h=0.018, tries=2))
    for name, pts in (("BandHigh", [(0.185, -0.050, 0.500), (0.100, -0.100, 0.560), (-0.030, -0.120, 0.585), (-0.160, -0.100, 0.560), (-0.245, -0.050, 0.500)]),
                      ("BandLow", [(0.216, -0.170, 0.425), (0.120, -0.226, 0.487), (-0.018, -0.248, 0.510), (-0.156, -0.226, 0.487), (-0.250, -0.170, 0.420)])):
        Q = upper_f.project(np.array([from_shoe(p) for p in pts]), 8)
        Q = Q + out_of(upper_f, Q) * 0.010
        shoe.append(tube(name, [Vector(q) for q in Q], [0.050, 0.054, 0.054, 0.054, 0.050], toe, 10, per=2, mat=SHOE))

    # ------------------------------------------------------------ hide what is buried, then one mesh

    band_f = Field(lambda P: np.where((P[:, 2] > low_z(np.degrees(np.abs(np.arctan2(P[:, 0], 0.15 - P[:, 1])))) + 0.11)
                                      & (P[:, 2] < high_z(np.degrees(np.abs(np.arctan2(P[:, 0], 0.15 - P[:, 1])))) - 0.06), -1.0, 1.0), *nowhere)
    cull(head, (hair_f, 0.05), (band_f, 0.0), (Field(lambda P: P[:, 2] - 3.38, *nowhere), 0.0))
    cull(hair, (skull_f, 0.08), (band_f, 0.0), (tie_f, 0.05))
    cull(tail, (tie_f, 0.04), (hair_f, 0.05))
    cull(tie, (hair_f, 0.04), (tail_f, 0.10))
    for o in parts:
        if o.name.startswith("Ear"):
            cull(o, (hair_f, 0.03))
    cull(jacket, (leggings_f, 0.06), (Field(neck, *nowhere), 0.02))
    cull(leggings, (jacket_f, 0.10), (upper_f, 0.09))
    cull(shoe[0], (leggings_f, 0.05), (Field(lambda P: P[:, 2] - 0.20, *nowhere, sym=False), 0.0))
    for o in shoe[2:]:
        cull(o, (upper_f, 0.045), (leggings_f, 0.16))                        # a tipped foot shows the back of the tongue
    parts.extend((head, hair, tail, tie, jacket, collar, leggings))
    for o in shoe:
        both(o)

    # how far the hands may come down: the arm turned about the shoulder
    arm_co = np.concatenate([sm._get_co(o) for o in parts if o.name in ("Hand", "Jacket")])
    arm_co = arm_co[((arm_co - s0) @ arm_v > 0.45) & (arm_co[:, 0] > 0.60)]
    for t in (8, 10, 12, 14, 16, 20, 23):
        a = math.radians(t)
        q = arm_co - s0
        q = np.stack([q[:, 0] * math.cos(a) + q[:, 2] * math.sin(a), q[:, 1], -q[:, 0] * math.sin(a) + q[:, 2] * math.cos(a)], 1) + s0
        print(f"[make] arm {35 - t} degrees out: {min(body_f(q).min(), leggings_f(q).min()):.3f} studs clear")

    for o in parts:
        print(f"[make] {o.name}: {ds.tris(o)} triangles")
    mats = materials(ds)
    for o in parts:                              # joining keeps each face's slot only if every part has the slots
        ds.set_materials(o, mats)
    her = ds.join(parts, "Jogger")
    ds.smooth(her, 50)

    def detail(face_):
        """Texture space by what players look at: the face most, the soles least."""
        c_, m = face_.center, face_.material_index
        if m == SKIN and c_.z > 3.6 and c_.y < 0.1:
            return 1.5
        if m in (WHITE, PUPIL, LIP, TEETH, NOSE, BROW, ZIP):
            return 1.4
        if m == SKIN and abs(c_.x) > 0.78 and c_.z < 2.6:                       # a hand in three patches, so none can fold over itself
            if abs(c_.x) < 1.045 and c_.z < 2.10:
                return 0.92                      # the thumb
            return 0.93 if face_.normal.x * math.copysign(0.797, c_.x) + face_.normal.z * 0.603 > 0 else 0.9
        if c_.z < 0.02 and face_.normal.z < -0.8:
            return 0.25
        return 0.9

    ds.unwrap_weighted(her, detail, size=TEX_SIZE)
    return her


def materials(ds):
    """Flat colours with a soft painted shadow where shapes meet, in slot order."""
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

    skin = ds.Graph("Skin")
    bowl = [skin.maprange(v, c - r, c + r, -1.0, 1.0, clamp=False)
            for v, c, r in ((skin.math("ABSOLUTE", skin.x), 0.660, 0.110), (skin.y, 0.284, 0.106), (skin.z, 4.182, 0.146))]
    far = skin.math("ADD", skin.math("ADD", *(skin.math("MULTIPLY", v, v) for v in bowl[:2])), skin.math("MULTIPLY", bowl[2], bowl[2]))
    shaded(skin, skin.mix("#f29f5e", "#e08a4c", skin.maprange(far, 1.10, 0.30)), 0.85, "#e09a78", 0.09)

    # the hair: a touch lighter on top, darker at the nape and in the curl
    hair = ds.Graph("Hair")
    tone = hair.mix("#4a210f", "#5f2f19", hair.maprange(hair.z, 3.70, 4.60))
    shaded(hair, hair.mix(tone, "#69371f", hair.maprange(hair.z, 4.90, 5.60)), 0.80, "#a07868", 0.20)

    # under her arms a painted shadow would stay behind when they swing
    jacket = ds.Graph("Jacket")
    beside = jacket.maprange(jacket.math("ABSOLUTE", jacket.x), 0.30, 0.40)
    under_arm = jacket.math("MULTIPLY", beside, jacket.maprange(jacket.z, 3.30, 3.16))
    shaded(jacket, "#fb3a87", 0.80, "#c47a96", 0.09, under_arm)

    return [skin.mat, flat("Nose", "#e78b50", 0.80, "#d99478", 0.10), flat("White", "#fbf8f6", 0.35, "#dccfc8", 0.05),
            flat("Pupil", "#2a1208", 0.35, "#ffffff", 0.02), flat("Lip", "#cc3148", 0.60, "#ffffff", 0.02), flat("Teeth", "#f7f3f0", 0.40, "#dccfcb", 0.03),
            flat("Brow", "#5f2f1d", 0.80, "#ffffff", 0.02), hair.mat, flat("Band", "#ff8a2c", 0.80, "#d98a5c", 0.10), jacket.mat,
            flat("Zip", "#ffb4cf", 0.60, "#d98aa8", 0.08), flat("Leggings", "#6a40b1", 0.80, "#9a86bc", 0.10),
            flat("Shoe", "#f4f1f0", 0.70, "#c9c1c0", 0.10), flat("Sole", "#efebea", 0.70, "#c9c1c0", 0.10)]
