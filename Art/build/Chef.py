"""The pastry chef, a bank customer: 5.67 studs to the top of his hat, facing -Y, in the reference's A-pose.

    py -3 Art/kit/make.py Chef [--bake]

Measured from Vault/Reference Images/characters/civilian_chef.png (125 pixels a stud, front, side and back view). Built like
the round guard, who has the same belly: soft shapes are distance fields turned into even quads (kit/human.py), hard ones
are lofts, and each sleeve is a closed piece with a round end inside the shoulder. Mirrored left to right, except the glint
in his eyes. The picture's side view has the trouser checks the other way round than its front and back; these follow those two.
"""
import math
import os

TEX_SIZE = 1024
PREVIEW_RES = (900, 1000)

(SKIN, NOSE, WHITE, PUPIL, SMILE, HAIR, TACHE, HAT, JACKET, SCARF, BUTTON, CHECK, SHOE) = range(13)

ARM = (0.600, 0.0, -0.800)                       # 37 degrees out from straight down
SHOULDER = (0.772, 0.300, 2.942)
WRIST = 1.200                                    # how far down the arm
FACE_BOX = (-0.80, 3.40, 0.80, 4.45)             # the painted part of the face: x0, z0, x1, z1
SHOE_AT, TOE_OUT = (0.550, -0.120), 10           # the middle of his left clog, and how far its toe turns out

# ---------------------------------------------------------------- the R15 rig (kit/rig15.py), in the A-pose above

on_arm = lambda d: tuple(s + a * d for s, a in zip(SHOULDER, ARM))
RIG = {
    "joints": {"LowerTorso": (0, 0.0, 1.42), "UpperTorso": (0, 0.0, 1.72), "Head": (0, 0.12, 3.20),
               "UpperArm": SHOULDER, "LowerArm": on_arm(0.60), "Hand": on_arm(WRIST),
               "UpperLeg": (0.448, 0.0, 1.16), "LowerLeg": (0.452, 0.0, 0.79), "Foot": (0.470, 0.02, 0.44)},
    # walk* and run*: real moments of the clips for wide arms, 507777826 and 507767714, turned into Blender's axes
    "poses": {"walk1": {"UpperTorso": (17, -1, 2), "Head": (-20, 0, -4), "LeftUpperArm": (16, -12, -10), "LeftLowerArm": (-37, 2, 1), "RightUpperArm": (-10, 14, 6),
                        "RightLowerArm": (-27, 1, 2), "LeftUpperLeg": (-95, -1, 5), "LeftLowerLeg": (71, 0, 0), "LeftFoot": (-1, 2, -1),
                        "RightUpperLeg": (7, 6, -4), "RightLowerLeg": (14, 0, 0), "RightFoot": (-2, 1, -3)},
              "run1": {"UpperTorso": (6, 1, -4), "Head": (-10, 4, 4), "LeftUpperArm": (-25, -9, -8), "LeftLowerArm": (-64, 0, 0), "RightUpperArm": (33, 11, 8),
                       "RightLowerArm": (-25, 0, 0), "LeftUpperLeg": (52, -1, -7), "LeftLowerLeg": (49, 0, 0), "LeftFoot": (-1, 2, -1),
                       "RightUpperLeg": (-54, -7, -10), "RightLowerLeg": (14, 0, 0), "RightFoot": (8, -2, 0)},
              "run2": {"UpperTorso": (16, 0, 1), "Head": (-22, 0, 0), "LeftUpperArm": (-6, -11, -8), "LeftLowerArm": (-17, 2, -1), "RightUpperArm": (8, 13, 7),
                       "RightLowerArm": (-37, 1, 1), "LeftUpperLeg": (-5, -1, 3), "LeftLowerLeg": (32, 0, 0), "LeftFoot": (-1, 2, -1),
                       "RightUpperLeg": (-99, 0, -9), "RightLowerLeg": (112, 0, 0), "RightFoot": (-14, 11, -15)},
              "crouch": {"LowerTorso": (40, 0, 0), "Head": (-10, 0, 0), "LeftUpperArm": (-149, 13, 8), "RightUpperArm": (-149, -13, -8),
                         "LeftLowerArm": (-100, 0, 0), "RightLowerArm": (-100, 0, 0), "LeftUpperLeg": (-108, 0, 0), "LeftLowerLeg": (136, 0, 0),
                         "LeftFoot": (-68, 0, 0), "RightUpperLeg": (-108, 0, 0), "RightLowerLeg": (136, 0, 0), "RightFoot": (-68, 0, 0)}},
    "arm_turn": 0,                               # the build prints how close his arms come to the belly
    "points": {"HatAttachment": ("Head", (0, 0.25, 5.60)), "GripAttachment": ("Hand", (1.680, 0.335, 1.540)),
               "ShoulderAttachment": ("UpperArm", (0.90, 0.30, 3.06))},
    "root": {"size": [2.0, 2.0, 1.0], "centre": [0, 2.42, 0]},              # Roblox studs, HumanoidRootPart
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
    low = lambda z: 0.95 * (1 - ramp(z, 1.45, 2.35))                       # how much of the jacket goes with his hips
    found = {}

    for s in range(shell.max() + 1):
        v = np.where(shell == s)[0]
        p, lo, hi = P[v], P[v].min(0), P[v].max(0)

        def put(**weights):
            for n, w in weights.items():
                W[v, ix[n]] = w
                own[v, ix[n]] = 1

        if (lo[2] + hi[2]) / 2 > 3.45:
            kind = "head"                        # hat, hair and moustache too; the neck turns in the scarf
            put(Head=1)
        elif hi[2] < 0.62:
            kind = "shoe"
            put(Foot=1)
        elif along[v].max() > 1.35 and lo[0] > 0.80:
            kind = "hand"
            hand = ramp(along[v], 1.12, 1.28)
            put(LowerArm=1 - hand, Hand=hand)
        elif lo[0] > 0.35 and along[v].max() > 1.0:
            kind = "sleeve"
            fore = ramp(along[v], 0.46, 0.74)
            put(UpperArm=1 - fore, LowerArm=fore)
        elif lo[2] < 0.80:
            kind = "trousers"
            # the leg is what stands under it; the seat stays with the body
            far = np.hypot((p[:, 0] - 0.448) / 0.43, (p[:, 1] + 0.05) / 0.60)
            leg = (1 - ramp(p[:, 2], 0.98, 1.30)) * (1 - ramp(far, 1.05, 1.40))
            shin = 1 - ramp(p[:, 2], 0.66, 0.92)
            shoe = 0.9 * (1 - ramp(p[:, 2], 0.42, 0.60))                      # its end stays in the clog when he squats
            put(LowerTorso=1 - leg, UpperLeg=leg * (1 - shin), LowerLeg=leg * shin * (1 - shoe), Foot=leg * shin * shoe)
        elif hi[0] > 0.90:
            kind = "jacket"
            hips = low(p[:, 2])
            put(UpperTorso=1 - hips, LowerTorso=hips)
        elif hi[2] < 2.55:
            kind = "button"                      # stiff, and as the cloth under its middle
            hips = low(np.full(len(p), p[:, 2].mean()))
            put(UpperTorso=1 - hips, LowerTorso=hips)
        else:
            kind = "scarf"
            put(UpperTorso=1)
        found[kind] = found.get(kind, 0) + 1
    print("[rig15] pieces:", found)
    return names, W, own


# ---------------------------------------------------------------- the painted blush and the shade over his eyes

def decals(out):
    import numpy as np
    from PIL import Image

    px, ss = 600, 2                              # pixels a stud, drawn twice as big and shrunk
    x0, z0, x1, z1 = FACE_BOX
    w, h = round((x1 - x0) * px * ss), round((z1 - z0) * px * ss)
    X, Z = np.meshgrid(x0 + (np.arange(w) + 0.5) / (px * ss), z1 - (np.arange(h) + 0.5) / (px * ss))
    X = np.abs(X)

    blush = 0.55 * np.exp(-((((X - 0.485) / 0.150) ** 2 + ((Z - 3.830) / 0.095) ** 2) ** 1.3))
    r = np.sqrt(((X - 0.226) / 0.170) ** 2 + ((Z - 4.098) / 0.182) ** 2)
    lid = 0.85 * np.clip((1.03 - r) / 0.16, 0, 1) * np.clip((Z - 4.06) / 0.10, 0, 1)

    rgb = np.zeros(X.shape + (3,)) + np.array([254, 186, 124.0])
    alpha = np.zeros(X.shape)
    for mask, color in ((blush, (255, 150, 112)), (lid, (244, 146, 78))):
        both = mask + alpha * (1 - mask)
        k = np.where(both > 0, mask / np.maximum(both, 1e-6), 0)[..., None]
        rgb, alpha = rgb * (1 - k) + np.array(color, float) * k, both
    img = np.concatenate([rgb, alpha[..., None] * 255], -1).round().astype(np.uint8)
    Image.fromarray(img, "RGBA").resize((w // ss, h // ss), Image.LANCZOS).save(os.path.join(out, "paint_face.png"))


def build(out_dir):
    import bmesh
    import bpy
    import numpy as np
    from mathutils import Vector

    import dsart as ds
    import sdfmesh as sm
    from human import Field, cull, ellipsoid_mesh, mirrored, pchip, quads, smax, smin, stack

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

    # ------------------------------------------------------------ where the hat sits

    tip = math.radians(15.5)
    up, fwd = Vector((0, math.sin(tip), math.cos(tip))), Vector((0, -math.cos(tip), math.sin(tip)))
    mid = Vector((0, 0.155, 4.325))              # the middle of the band's lower edge
    brim = pchip([-0.60, -0.30, -0.16, -0.08, -0.03, 0.0, 0.06, 0.60], [1.300, 0.860, 0.715, 0.645, 0.612, 0.594, 0.580, 0.560])

    def under_hat(P):
        """How far out of the hat's opening a point is: hair and forehead narrow to slip under its edge."""
        h = (P - np.array(mid)) @ np.array(up)
        return np.hypot(P[:, 0], (P - np.array(mid)) @ np.array(fwd) / 1.045) - brim(np.clip(h, -0.6, 0.6))

    # ------------------------------------------------------------ head and ears

    skull_ = stack([(3.095, 0, 0.160, -0.440, -0.020), (3.125, 0, 0.270, -0.545, 0.100), (3.165, 0, 0.360, -0.625, 0.200), (3.210, 0, 0.440, -0.695, 0.300),
                    (3.270, 0, 0.520, -0.755, 0.400), (3.330, 0, 0.585, -0.797, 0.475), (3.400, 0, 0.640, -0.822, 0.540), (3.470, 0, 0.677, -0.832, 0.585),
                    (3.550, 0, 0.700, -0.834, 0.630), (3.630, 0, 0.706, -0.834, 0.665), (3.700, 0, 0.700, -0.815, 0.690), (3.780, 0, 0.683, -0.775, 0.710),
                    (3.860, 0, 0.655, -0.725, 0.730), (3.950, 0, 0.625, -0.672, 0.742), (4.050, 0, 0.605, -0.606, 0.742), (4.130, 0, 0.590, -0.570, 0.730),
                    (4.210, 0, 0.572, -0.545, 0.715), (4.300, 0, 0.548, -0.525, 0.690), (4.400, 0, 0.515, -0.500, 0.655), (4.500, 0, 0.475, -0.460, 0.600),
                    (4.600, 0, 0.420, -0.400, 0.530), (4.700, 0, 0.330, -0.300, 0.420)], p=2.12, egg=0.12)
    neck = sm.Cone((0, 0.100, 2.900), (0, 0.090, 3.320), 0.400, 0.400)       # hidden, until a clip tips his head back
    skull_f = Field(lambda P: smax(smin(skull_(P), neck(P), 0.24), under_hat(P), 0.020), (-0.82, -0.94, 2.92), (0.82, 0.86, 4.80))
    head = quads("Head", skull_f, 900, SKIN, h=0.028)

    def on(field, X, Z, lo=-1.4, hi=0.2):
        """Where a shape is, straight behind points of the front view."""
        X, Z = np.atleast_1d(np.asarray(X, float)), np.atleast_1d(np.asarray(Z, float))
        ys = np.linspace(lo, hi, 161)
        P = np.stack([np.repeat(X, 161), np.tile(ys, len(X)), np.repeat(Z, 161)], 1)
        i = np.argmax((field(P) < 0).reshape(len(X), 161), axis=1)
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

    def laid(field, X, Z, lift):
        """Points on a shape as seen from the front, lifted off it."""
        Q = on(field, X, Z)
        return Q + out_of(field, Q) * np.reshape(lift, (-1, 1))

    ear = sm.Ellipsoid((0.735, 0.304, 3.840), (0.140, 0.186, 0.240), axis=(0.06, 0.04, 1), side=(1, -0.30, 0))
    dish = sm.Ellipsoid((0.884, 0.262, 3.862), (0.074, 0.118, 0.148), axis=(0.06, 0.04, 1), side=(1, -0.30, 0))
    ear_f = Field(lambda P: smax(ear(P), -dish(P), 0.060), (0.50, 0.04, 3.54), (0.96, 0.56, 4.14), sym=False)
    both(cull(quads("Ear", ear_f, 220, SKIN, h=0.018, tries=2), (skull_f, 0.03)))

    # ------------------------------------------------------------ hair: down to the nape, with a blunt sideburn

    locks = stack([(3.360, 0, 0.200, -0.300, 0.500), (3.420, 0, 0.360, -0.300, 0.575), (3.480, 0, 0.470, -0.300, 0.632), (3.550, 0, 0.545, -0.300, 0.684),
                   (3.630, 0, 0.595, -0.300, 0.727), (3.720, 0, 0.632, -0.300, 0.775), (3.820, 0, 0.652, -0.300, 0.800), (3.930, 0, 0.662, -0.300, 0.814),
                   (4.040, 0, 0.668, -0.300, 0.806), (4.150, 0, 0.672, -0.300, 0.790), (4.230, 0, 0.668, -0.300, 0.758), (4.310, 0, 0.655, -0.300, 0.735),
                   (4.380, 0, 0.635, -0.300, 0.710), (4.460, 0, 0.610, -0.300, 0.680), (4.560, 0, 0.550, -0.300, 0.620), (4.660, 0, 0.460, -0.300, 0.520)], p=2.2)

    # where he has no hair, seen from his left side (y, z): his face, down to the sideburn, under the ear, then the nape
    BARE = np.array([(-2.0, 4.900), (-0.020, 4.900), (-0.040, 4.572), (-0.072, 4.388), (-0.096, 4.292), (-0.088, 4.212), (-0.048, 4.148), (-0.032, 4.100), (-0.044, 4.036),
                     (-0.040, 3.980), (-0.010, 3.944), (0.032, 3.932), (0.080, 3.948), (0.112, 3.996), (0.170, 4.030), (0.296, 4.000), (0.390, 3.900), (0.405, 3.770),
                     (0.365, 3.660), (0.362, 3.625), (0.384, 3.572), (0.424, 3.508), (0.480, 3.444), (0.536, 3.388), (0.640, 3.320), (0.640, 3.000), (-2.0, 3.000)])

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

    nape = pchip([0, 0.20, 0.36, 0.45, 0.52, 0.59, 0.632, 0.66, 0.75], [3.390, 3.405, 3.455, 3.495, 3.535, 3.605, 3.700, 3.800, 4.100])   # its lower edge from behind

    def hair_fn(P):
        d = smin(locks(P), skull_(P) - 0.044, 0.03)
        hem = np.where(P[:, 1] > 0.30, nape(np.abs(P[:, 0])), 3.0)
        return smax(smax(smax(d, bare(P), 0.036), hem - P[:, 2], 0.030), under_hat(P), 0.020)

    hair_f = Field(hair_fn, (-0.80, -0.18, 3.30), (0.80, 0.90, 4.80))
    hair = quads("Hair", hair_f, 1350, HAIR, h=0.018)

    # ------------------------------------------------------------ face

    nose_f = Field(sm.Ellipsoid((0, -0.800, 3.872), (0.212, 0.186, 0.172)), (-0.28, -1.04, 3.64), (0.28, -0.56, 4.08))
    parts.append(cull(ellipsoid_mesh(ds, "Nose", nose_f.fn.c, nose_f.fn.r, 20, 10, NOSE, axis="y"), (skull_f, 0.02)))

    EYE = (0.230, 4.070, 0.144, 0.152)           # across, up, half width, half height, as seen from the front

    def bulge(X, Z):
        r2 = ((np.abs(X) - EYE[0]) / EYE[2]) ** 2 + ((Z - EYE[1]) / EYE[3]) ** 2
        return 0.050 * np.sqrt(np.clip(1.02 - r2, 0, 1))

    def disc(name, field, cx, cz, rx, rz, segs, rims, mat, base=None):
        """An oval patch on a shape: rims are (share of its radius, lift), from the buried edge to the middle."""
        a = np.linspace(0, 2 * math.pi, segs, endpoint=False)
        base = base or (lambda X, Z: np.zeros(len(X)))
        rings = []
        for k, lift in rims:
            X, Z = cx + rx * k * np.cos(a), cz + rz * k * np.sin(a)
            rings.append([Vector(q) for q in laid(field, X, Z, base(X, Z) + lift)])
        X, Z = np.array([cx]), np.array([cz])
        return ds.loft(name, rings, [mat] * (len(rings) - 1), start=None, end=Vector(laid(field, X, Z, base(X, Z) + rims[-1][1])[0]))

    both(disc("Eye", skull_f, *EYE, 26, [(1.02, -0.022), (1.0, 0.0), (0.94, 0.0), (0.80, 0.0), (0.56, 0.0), (0.28, 0.0)], WHITE, bulge))
    both(disc("Pupil", skull_f, 0.166, 4.058, 0.086, 0.112, 20, [(1.03, -0.010), (0.97, 0.010), (0.62, 0.012), (0.30, 0.012)], PUPIL, bulge))
    for x in (-0.150, 0.168):                                                 # the same side on both, as light is
        parts.append(disc("Glint", skull_f, x, 4.118, 0.026, 0.026, 12, [(1.02, 0.006), (0.94, 0.0160), (0.5, 0.0170)], WHITE, bulge))

    brow = [(0.140, 4.398, 0.058), (0.196, 4.398, 0.064), (0.256, 4.392, 0.065), (0.318, 4.358, 0.058), (0.366, 4.306, 0.038)]
    pts = laid(skull_f, [b[0] for b in brow], [b[1] for b in brow], 0.006)
    both(tube("Brow", pts, [b[2] for b in brow], (0, 1, 0.2), 10, per=2, mat=HAIR, flat=0.62))

    tache = [(0.100, 3.654, 0.027), (0.150, 3.652, 0.029), (0.205, 3.658, 0.024), (0.255, 3.672, 0.016), (0.298, 3.692, 0.007)]
    pts = laid(skull_f, [b[0] for b in tache], [b[1] for b in tache], 0.002)
    both(tube("Moustache", pts, [b[2] for b in tache], (0, 1, 0), 8, per=2, mat=TACHE, flat=0.75))

    smile = [(0.0, 3.504), (0.075, 3.508), (0.150, 3.523), (0.225, 3.556), (0.280, 3.598), (0.308, 3.630)]
    line = ds.spline([(-x, 0, z) for x, z in smile[:0:-1]] + [(x, 0, z) for x, z in smile], 3)
    path = [Vector(q) for q in laid(skull_f, [p[0] for p in line], [p[2] for p in line], 0.0)]
    outward = [Vector(n) for n in out_of(skull_f, np.array([p[:] for p in path]))]
    wide = np.interp(np.abs([p[0] for p in line]), [0, 0.20, 0.31], [0.0185, 0.0170, 0.0125])
    parts.append(ds.sweep("Smile", path, outward, lambda i: [(a * 0.024 - 0.008, b * wide[i]) for a, b in ds.circle_profile(1, 6)],
                          [SMILE] * (len(path) - 1), start=path[0] + (path[0] - path[1]).normalized() * 0.010,
                          end=path[-1] + (path[-1] - path[-2]).normalized() * 0.010))

    # ------------------------------------------------------------ the tall hat: a band tipped back 15 degrees and four puffs

    rows = []
    for r, h in ((0.480, 0.050), (0.560, 0.008), (0.590, 0.000), (0.608, 0.012), (0.615, 0.040), (0.617, 0.130), (0.621, 0.250), (0.627, 0.370), (0.632, 0.480),
                 (0.624, 0.535), (0.590, 0.565), (0.400, 0.580)):
        rows.append([mid + Vector((r * math.sin(2 * math.pi * i / 40), 0, 0)) + fwd * (0.09 * h + 1.045 * r * math.cos(2 * math.pi * i / 40)) + up * h for i in range(40)])
    band = ds.loft("Band", rows, [HAT] * (len(rows) - 1), start=None, end=mid + up * 0.580)
    front, aside, behind = (sm.Ellipsoid((0, -0.264, 5.306), (0.420, 0.384, 0.366)), sm.Ellipsoid((0.500, 0.304, 5.188), (0.398, 0.430, 0.402)),
                            sm.Ellipsoid((0, 0.840, 5.004), (0.425, 0.394, 0.430)))
    heart = sm.Ellipsoid((0, 0.310, 5.100), (0.600, 0.700, 0.460))
    puff_f = Field(lambda P: smin(smin(smin(front(P), aside(P), 0.050), behind(P), 0.050), heart(P), 0.050), (-0.98, -0.72, 4.50), (0.98, 1.32, 5.76))
    puffs = quads("Puffs", puff_f, 900, HAT, h=0.032)

    # ------------------------------------------------------------ the jacket: belly and shoulders, then the sleeves

    torso = stack([(1.385, 0, 0.860, -0.900, 0.720), (1.420, 0, 0.950, -0.985, 0.815), (1.480, 0, 1.020, -1.035, 0.865), (1.560, 0, 1.060, -1.075, 0.895),
                   (1.660, 0, 1.080, -1.112, 0.920), (1.780, 0, 1.087, -1.138, 0.952), (1.900, 0, 1.085, -1.152, 0.958), (2.000, 0, 1.072, -1.152, 0.954),
                   (2.100, 0, 1.050, -1.144, 0.940), (2.210, 0, 1.012, -1.122, 0.916), (2.320, 0, 0.972, -1.085, 0.892), (2.440, 0, 0.928, -1.040, 0.866),
                   (2.550, 0, 0.885, -0.976, 0.834), (2.660, 0, 0.843, -0.895, 0.800), (2.770, 0, 0.803, -0.800, 0.752), (2.880, 0, 0.765, -0.700, 0.714),
                   (2.970, 0, 0.732, -0.600, 0.680), (3.030, 0, 0.705, -0.515, 0.655), (3.065, 0, 0.690, -0.430, 0.640), (3.085, 0, 0.680, -0.300, 0.630),
                   (3.110, 0, 0.665, -0.160, 0.615), (3.200, 0, 0.600, -0.060, 0.560), (3.280, 0, 0.480, 0.040, 0.470), (3.330, 0, 0.360, 0.100, 0.400)], p=2.1)
    # in front it ends flat and low inside the scarf, so the neck stands in it instead of grazing it
    s0, arm_v = np.array(SHOULDER), np.array(ARM)
    slope = sm.Cone((0.480, 0.220, 2.985), (0.780, 0.290, 2.885), 0.215, 0.218, flat=1.25)
    stub = sm.Cone(s0 - arm_v * 0.04, s0, 0.212, 0.214, flat=1.26)
    jacket_f = Field(lambda P: smin(smin(torso(P), slope(P), 0.10), stub(P), 0.100), (-1.25, -1.25, 1.30), (1.25, 1.05, 3.42))
    jacket = quads("Jacket", jacket_f, 1000, JACKET, h=0.032)

    end = [(0.030 - 0.216 * math.sin(a), 0.216 * math.cos(a)) for a in map(math.radians, (72, 48, 24, 0))]
    length = end + [(0.10, 0.228), (0.19, 0.241), (0.28, 0.252), (0.37, 0.261), (0.45, 0.268), (0.52, 0.273), (0.58, 0.276), (0.64, 0.279), (0.70, 0.281), (0.78, 0.284),
                    (0.86, 0.285), (0.900, 0.287)]
    # the cuff is turned up: it stands off the sleeve above, and closes on the skin below, so there is no gap to look into
    turned = [(0.884, 0.303), (0.893, 0.317), (0.930, 0.322), (1.000, 0.322), (1.080, 0.324), (1.145, 0.324), (1.185, 0.315), (1.205, 0.295), (1.203, 0.270), (1.185, 0.240),
              (1.150, 0.215)]
    both(ds.loft("Sleeve", [ds.ellipse_ring(s0 + arm_v * d, (-ARM[2], 0, ARM[0]), (0, 1, 0), r, r * 1.30, 24) for d, r in length + turned],
                 [JACKET] * (len(length) + len(turned) - 1), start=tuple(s0 - arm_v * 0.186), end=None))

    for x, z in ((0.322, 2.336), (0.332, 1.844)):
        both(disc("Button", jacket_f, x, z, 0.104, 0.104, 20, [(1.00, -0.060), (1.0, 0.010), (0.93, 0.024), (0.75, 0.031), (0.40, 0.035)], BUTTON))

    # ------------------------------------------------------------ the neckerchief: a flat roll round the neck, a knot, two ends

    half = [(0.000, 0.575, 3.252, 0.138), (0.250, 0.545, 3.258, 0.134), (0.450, 0.420, 3.275, 0.122), (0.575, 0.210, 3.282, 0.108), (0.578, -0.020, 3.238, 0.100),
            (0.490, -0.245, 3.156, 0.100), (0.340, -0.415, 3.076, 0.104), (0.170, -0.538, 3.024, 0.102), (0.000, -0.596, 3.008, 0.090)]
    way = ds.spline([p[:3] for p in half], 4)
    tall = pchip(range(len(half)), [p[3] for p in half])(np.linspace(0, len(half) - 1, len(way)))
    way, tall = way + [Vector((-p.x, p.y, p.z)) for p in way[-2:0:-1]], list(tall) + list(tall[-2:0:-1])
    n, lean = len(way), math.radians(20)         # its upper edge leans in to the neck
    rows = []
    for i, (c, t_) in enumerate(zip(way, tall)):
        t = (way[(i + 1) % n] - way[i - 1]).normalized()
        o = Vector((c.x, c.y + 0.02, 0)).normalized()
        o = (o - t * o.dot(t)).normalized()
        b = t.cross(o)
        b = b if b.z > 0 else -b
        o, b = o * math.cos(lean) + b * math.sin(lean), b * math.cos(lean) - o * math.sin(lean)
        edge = lambda v: math.copysign(abs(v) ** 0.80, v)
        rows.append([c + o * (0.068 * edge(math.cos(a))) + b * (t_ * edge(math.sin(a))) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)])
    bm = bmesh.new()
    vs = [[bm.verts.new(q) for q in row] for row in rows]
    for i in range(n):
        for j in range(12):
            bm.faces.new((vs[i][j], vs[(i + 1) % n][j], vs[(i + 1) % n][(j + 1) % 12], vs[i][(j + 1) % 12])).material_index = SCARF
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("Scarf")
    bm.to_mesh(me)
    bm.free()
    scarf = bpy.data.objects.new("Scarf", me)
    bpy.context.scene.collection.objects.link(scarf)
    parts.append(scarf)
    knot = ellipsoid_mesh(ds, "Knot", (0, -0.668, 2.982), (0.118, 0.092, 0.122), 18, 9, SCARF, axis="y")
    parts.append(knot)
    ends = [(0.060, 2.950, 0.062), (0.138, 2.886, 0.108), (0.232, 2.796, 0.128), (0.318, 2.698, 0.108), (0.388, 2.608, 0.046)]
    pts = laid(jacket_f, [e[0] for e in ends], [e[1] for e in ends], [0.066, 0.074, 0.074, 0.066, 0.052])
    face_out = out_of(jacket_f, on(jacket_f, [0.236], [2.80]))[0]
    both(tube("ScarfEnd", pts, [e[2] for e in ends], face_out, 12, per=3, mat=SCARF, flat=0.42))

    # ------------------------------------------------------------ hands: the round guard's, whose arms hang the same way

    wrist = np.array(on_arm(WRIST))
    G = 1.02
    c, s = math.cos(math.radians(1.5)), math.sin(math.radians(1.5))              # turned a little outwards at the wrist
    spin = np.array(((c, 0, -s), (0, 1, 0), (s, 0, c)))
    at = lambda p: wrist + spin @ ((np.array(p) - np.array((1.435, 0.435, 1.875))) * G)
    limb = [(sm.Cone(s0 + arm_v * 1.02, wrist, 0.240, 0.246, flat=1.26), 0.0),
            (sm.Cone(wrist, at((1.540, 0.455, 1.730)), 0.246, 0.250 * G, flat=1.33), 0.05),
            (sm.Ellipsoid(at((1.582, 0.468, 1.690)), np.array((0.236, 0.352, 0.250)) * G, axis=(0.45, 0, -0.89), side=(0.89, 0, 0.45)), 0.07)]
    fingers = [((1.585, 0.272, 1.620), (1.605, 0.270, 1.290), 0.122, 0.128), ((1.665, 0.507, 1.620), (1.695, 0.507, 1.262), 0.122, 0.128),
               ((1.750, 0.725, 1.620), (1.790, 0.725, 1.350), 0.112, 0.118)]
    fingers = [sm.Cone(at(p), at(q), a * G, b * G) for p, q, a, b in fingers]
    thumb = sm.Cone(at((1.350, 0.180, 1.800)), at((1.308, 0.070, 1.505)), 0.140 * G, 0.130 * G)

    def hand_fn(P):
        d = None
        for shape, k in limb:
            d = shape(P) if d is None else smin(d, shape(P), max(k, 1e-3))
        f = np.full(len(P), 10.0)
        for finger in fingers:
            f = smin(f, finger(P), 0.004)
        return smin(smin(d, f, 0.028), thumb(P), 0.055)

    hand = quads("Hand", Field(hand_fn, (0.98, -0.32, 1.05), (2.16, 0.86, 2.46), sym=False), 860, SKIN, h=0.018, tries=5)
    cull(hand, (Field(lambda P: (P - s0) @ arm_v - 1.130, *nowhere, sym=False), 0.0))
    both(hand)

    # ------------------------------------------------------------ trousers: wide straight legs, checked by the paint

    seat = stack([(1.060, 0, 0.450, -0.330, 0.280), (1.100, 0, 0.660, -0.500, 0.420), (1.140, 0, 0.800, -0.620, 0.500), (1.200, 0, 0.862, -0.710, 0.555),
                  (1.320, 0, 0.895, -0.800, 0.675), (1.450, 0, 0.930, -0.860, 0.740), (1.600, 0, 0.930, -0.860, 0.740)], p=2.5, k=0.03)
    leg = stack([(0.360, 0.456, 0.366, -0.496, 0.486), (0.530, 0.456, 0.380, -0.520, 0.496), (0.650, 0.454, 0.384, -0.540, 0.492), (0.756, 0.451, 0.389, -0.558, 0.500),
                 (0.870, 0.448, 0.395, -0.582, 0.502), (0.980, 0.443, 0.403, -0.604, 0.508), (1.100, 0.440, 0.412, -0.640, 0.520), (1.250, 0.436, 0.420, -0.680, 0.540)],
                p=3.0, k=0.05)
    trousers_f = Field(lambda P: smin(seat(P), leg(P), 0.024), (-1.02, -0.94, 0.33), (1.02, 0.82, 1.66))
    trousers = quads("Trousers", trousers_f, 1150, CHECK, h=0.024)

    # ------------------------------------------------------------ clogs, in the shoe's own axes: across, back, up

    turn = math.radians(TOE_OUT)
    toe, side = np.array((math.sin(turn), -math.cos(turn), 0)), np.array((math.cos(turn), math.sin(turn), 0))
    at_shoe = np.array((*SHOE_AT, 0.0))
    to_shoe = lambda P: np.stack([(P - at_shoe) @ side, -((P - at_shoe) @ toe), P[:, 2]], 1)
    from_shoe = lambda q: at_shoe + side * q[0] - toe * q[1] + np.array((0, 0, q[2]))
    upper = stack([(0.085, 0, 0.446, -0.638, 0.628), (0.180, 0, 0.460, -0.652, 0.640), (0.260, 0, 0.462, -0.654, 0.642), (0.330, 0, 0.452, -0.640, 0.634),
                   (0.390, 0, 0.420, -0.605, 0.610), (0.440, 0, 0.368, -0.548, 0.572), (0.480, 0, 0.300, -0.470, 0.515), (0.515, 0, 0.200, -0.350, 0.420)], p=2.5, k=0.035)
    upper_f = Field(lambda P: upper(to_shoe(P)), (0.00, -0.86, 0.04), (1.12, 0.62, 0.58), sym=False)
    clog = [quads("Upper", upper_f, 300, SHOE, h=0.022)]
    t = np.linspace(0, 2 * math.pi, 32, endpoint=False)
    edge = lambda c: np.sign(c) * np.abs(c) ** (2 / 2.6)
    rim = np.stack([0.470 * edge(np.sin(t)), 0.664 * edge(np.cos(t))], 1)
    rows = []
    for inset, z in ((0.095, 0.000), (0.045, 0.010), (0.014, 0.040), (0.000, 0.080), (0.002, 0.108), (0.016, 0.122), (0.060, 0.126)):
        k = 1 - inset / np.linalg.norm(rim, axis=1)
        rows.append([Vector(from_shoe((x * f, y * f, z))) for (x, y), f in zip(rim, k)])
    clog.append(ds.loft("Sole", rows, [SHOE] * (len(rows) - 1), end=None))

    # ------------------------------------------------------------ hide what is buried, then one mesh

    up_, fwd_, mid_ = np.array(up), np.array(fwd), np.array(mid)
    in_band = Field(lambda P: np.maximum(np.hypot(P[:, 0], (P - mid_) @ fwd_ / 1.045) - 0.590, 0.060 - (P - mid_) @ up_), *nowhere)
    in_drum = Field(lambda P: np.maximum(in_band(P), (P - mid_) @ up_ - 0.560), *nowhere)
    in_hat = Field(lambda P: np.minimum(in_band(P), puff_f(P)), *nowhere)
    cull(head, (in_hat, 0.0), (hair_f, 0.035))
    cull(hair, (in_hat, 0.0), (skull_f, 0.025))
    cull(band, (puff_f, 0.02))
    cull(puffs, (in_drum, 0.03))
    cull(jacket, (trousers_f, 0.06))
    cull(trousers, (jacket_f, 0.12), (upper_f, 0.05))
    cull(knot, (jacket_f, 0.03))
    for o in clog[:1]:
        cull(o, (Field(leg, *nowhere), 0.05), (Field(lambda P: P[:, 2] - 0.105, *nowhere, sym=False), 0.0))
    parts.extend((head, hair, band, puffs, jacket, trousers))
    for o in clog:
        both(o)

    # how far the hanging arm stays from the belly, by how far it is turned in from the A-pose
    arm_co = np.concatenate([sm._get_co(o) for o in parts if o.name in ("Hand", "Sleeve")]) - s0
    arm_co = arm_co[(arm_co @ arm_v > 0.70)]
    for turned_ in range(0, 21, 4):
        c, s = math.cos(math.radians(turned_)), math.sin(math.radians(turned_))
        q = np.stack([arm_co[:, 0] * c + arm_co[:, 2] * s, arm_co[:, 1], arm_co[:, 2] * c - arm_co[:, 0] * s], 1) + s0
        print(f"[make] arm {37 - turned_} degrees out: {min(Field(torso, *nowhere)(q).min(), trousers_f(q).min()):.3f} studs clear")

    for o in parts:
        print(f"[make] {o.name}: {ds.tris(o)} triangles")
    mats = materials(ds, out_dir)
    for o in parts:                              # joining keeps each face's slot only if every part has the slots
        ds.set_materials(o, mats)
    him = ds.join(parts, "Chef")
    ds.smooth(him, 50)

    def detail(face_):
        """Texture space by what players look at: the face most, the plain white cloth less, the soles least."""
        c_, m = face_.center, face_.material_index
        if m == SKIN and c_.z > 3.0:
            # the front is a group of its own, so it is laid out straight on
            return 1.9 if face_.normal.y < -0.5 and abs(c_.x) < 0.72 and c_.y < 0.1 else 1.1
        if m in (WHITE, PUPIL, SMILE, TACHE, NOSE):
            return 1.4
        if m == SKIN:
            return 0.95 if face_.normal.x * math.copysign(0.80, c_.x) + face_.normal.z * 0.60 > 0 else 0.91
        if c_.z < 0.02 and face_.normal.z < -0.8:
            return 0.25
        return {CHECK: 1.2, SCARF: 1.0, HAT: 0.75, JACKET: 0.74, HAIR: 0.8}.get(m, 0.9)

    ds.unwrap_weighted(him, detail, size=TEX_SIZE)
    return him


def materials(ds, out_dir):
    """Flat colours with a soft painted shadow where shapes meet, in slot order."""
    def shaded(g, color, rough, shade, reach=0.16, clear=None):
        # skin buried inside another shape sees no light at all: it stays bright, or its dark texels bleed out along the join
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
    x0, z0, x1, z1 = FACE_BOX
    paint, alpha = skin.decal(os.path.join(out_dir, "paint_face.png"), skin.maprange(skin.x, x0, x1, clamp=False), skin.maprange(skin.z, z0, z1, clamp=False))
    tone = skin.mix("#feba7c", paint, skin.math("MULTIPLY", alpha, skin.math("LESS_THAN", skin.y, -0.10)))
    bowl = [skin.maprange(v, c - r, c + r, -1.0, 1.0, clamp=False)
            for v, c, r in ((skin.math("ABSOLUTE", skin.x), 0.800, 0.100), (skin.y, 0.262, 0.120), (skin.z, 3.862, 0.150))]
    far = skin.math("ADD", skin.math("ADD", *(skin.math("MULTIPLY", v, v) for v in bowl[:2])), skin.math("MULTIPLY", bowl[2], bowl[2]))
    neck = skin.math("MULTIPLY", skin.maprange(skin.z, 3.330, 3.200), skin.maprange(skin.math("ABSOLUTE", skin.x), 0.80, 0.70))
    shaded(skin, skin.mix(tone, "#f2985a", skin.maprange(far, 1.20, 0.30)), 0.85, "#dc9064", 0.12, neck)

    # under his arms a painted shadow would stay behind when they swing
    jacket = ds.Graph("Jacket")
    beside = jacket.math("MULTIPLY", jacket.maprange(jacket.math("ABSOLUTE", jacket.x), 0.46, 0.60), jacket.maprange(jacket.z, 1.50, 1.65))
    shaded(jacket, "#f5f2f4", 0.80, "#bdb8be", 0.12, jacket.math("MULTIPLY", beside, 0.97))

    # big checks: straight up and down on the front and back, three columns round each side, three rows
    check = ds.Graph("Check")
    m, ax = check.math, check.math("ABSOLUTE", check.x)
    less = lambda v, at: m("LESS_THAN", v, at)
    flip = lambda a, b: m("ABSOLUTE", m("SUBTRACT", a, b))                     # one or the other, not both
    inner = less(ax, 0.104)
    corner = lambda y: m("ADD", m("MULTIPLY", m("SUBTRACT", ax, 0.806), 0.8), m("MULTIPLY", y, 0.6))
    outer = m("MULTIPLY", m("GREATER_THAN", corner(m("ADD", check.y, 0.470)), 0.0), m("GREATER_THAN", corner(m("SUBTRACT", 0.410, check.y)), 0.0))
    column = flip(flip(inner, less(ax, 0.462)), outer)                         # 1: the half beside the other leg, and the side
    middle = m("MULTIPLY", less(check.y, 0.125), m("GREATER_THAN", check.y, -0.185))
    column = flip(column, m("MULTIPLY", middle, m("MAXIMUM", inner, outer)))
    row = m("MULTIPLY", less(check.z, 1.100), m("GREATER_THAN", check.z, 0.772))
    shaded(check, check.mix("#c6c3c8", "#3b3f46", flip(column, m("SUBTRACT", 1.0, row))), 0.85, "#96949e", 0.12)

    # the clog's sole: a thin dark line above it
    shoe = ds.Graph("Shoe")
    welt = shoe.maprange(shoe.math("ABSOLUTE", shoe.math("SUBTRACT", shoe.z, 0.126)), 0.020, 0.010)
    shaded(shoe, shoe.mix("#302e2f", "#171516", welt), 0.70, "#8a8a90", 0.10)

    return [skin.mat, flat("Nose", "#fea873", 0.80, "#dc8a5c", 0.12), flat("White", "#fbf9f8", 0.35, "#dccfc8", 0.05),
            flat("Pupil", "#2a1a14", 0.35, "#ffffff", 0.02), flat("Smile", "#9a3614", 0.80, "#ffffff", 0.02),
            flat("Hair", "#562b17", 0.85, "#a5745a", 0.12), flat("Moustache", "#6d3519", 0.85, "#ffffff", 0.02),
            flat("Hat", "#f6f3f5", 0.80, "#b9b4bb", 0.20), jacket.mat, flat("Scarf", "#d8211d", 0.80, "#a05858", 0.10),
            flat("Button", "#434245", 0.70, "#8a8a90", 0.06), check.mat, shoe.mat]
