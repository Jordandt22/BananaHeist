"""The businessman, a bank customer: 5.7 studs to the top of his hair, facing -Y, in the reference's A-pose.

    py -3 Art/kit/make.py Businessman [--bake]

Measured from Vault/Reference Images/characters/civilian_businessman.png (125 pixels a stud, front, side and back view).
Built like the bank manager: skin, hair, trousers and shoes are distance fields turned into even quads (kit/human.py), the
jacket is an open cloth with a folded edge, the rest are lofts. Mirrored left to right, except the quiff, the eyebrows, the
stripes of his tie and the glint in his eyes.
"""
import math

TEX_SIZE = 1024
PREVIEW_RES = (900, 1000)

(SKIN, NOSE, WHITE, PUPIL, MOUTH, HAIR, BROW, SUIT, TROUSERS, SHIRT, TIE, SHOE) = range(12)

ARM = (0.5045, 0.0600, -0.8613)                  # 30 degrees out from straight down, and a little back
SHOULDER = (0.405, 0.235, 3.300)

# the jacket: height, half width, back
COAT = [(2.100, 0.466, 0.472), (2.200, 0.465, 0.474), (2.300, 0.461, 0.474), (2.400, 0.452, 0.473), (2.500, 0.443, 0.476), (2.600, 0.433, 0.478),
        (2.700, 0.425, 0.478), (2.800, 0.417, 0.476), (2.900, 0.410, 0.472), (3.000, 0.404, 0.467), (3.100, 0.396, 0.460), (3.200, 0.385, 0.450),
        (3.300, 0.362, 0.432), (3.400, 0.318, 0.400), (3.470, 0.270, 0.360), (3.540, 0.215, 0.332), (3.610, 0.180, 0.320)]
# its open front edge: how far from the middle, and how far forward
EDGE_Z = [2.100, 2.128, 2.140, 2.165, 2.200, 2.285, 2.350, 2.420, 2.550, 2.700, 2.800, 2.900, 3.000, 3.100, 3.200, 3.300, 3.400, 3.540]
EDGE_X = [0.330, 0.310, 0.262, 0.207, 0.168, 0.115, 0.095, 0.082, 0.088, 0.105, 0.115, 0.119, 0.122, 0.127, 0.138, 0.150, 0.165, 0.185]
FRONT_Z = [2.10, 2.30, 2.40, 2.50, 2.60, 2.70, 2.80, 2.90, 3.00, 3.10, 3.20, 3.30, 3.40, 3.50, 3.54]
FRONT_Y = [-0.268, -0.266, -0.256, -0.232, -0.212, -0.196, -0.183, -0.170, -0.155, -0.136, -0.108, -0.068, -0.020, 0.030, 0.050]

# ---------------------------------------------------------------- the R15 rig (kit/rig15.py), in the A-pose above

on_arm = lambda d: tuple(s + a * d for s, a in zip(SHOULDER, ARM))
RIG = {
    "joints": {"LowerTorso": (0, 0.08, 2.16), "UpperTorso": (0, 0.10, 2.50), "Head": (0, 0.11, 3.64),
               "UpperArm": SHOULDER, "LowerArm": on_arm(0.57), "Hand": on_arm(1.14),
               "UpperLeg": (0.210, 0.07, 2.00), "LowerLeg": (0.268, 0.20, 1.18), "Foot": (0.332, 0.19, 0.44)},
    # walk* and run*: real moments of Roblox's clips 913402848 and 913376220, turned into Blender's axes
    "poses": {"walk1": {"UpperTorso": (4, -3, 4), "LeftUpperArm": (10, 5, -13), "LeftLowerArm": (-30, -1, 1), "LeftHand": (0, 7, 4), "RightUpperArm": (-8, 37, 49),
                       "RightLowerArm": (-51, 2, 3), "RightHand": (-2, -1, 0), "LeftUpperLeg": (-46, -3, 6), "LeftLowerLeg": (5, -3, 1),
                       "LeftFoot": (3, 2, 0), "RightUpperLeg": (-11, -2, -13), "RightLowerLeg": (49, 3, 4), "RightFoot": (-22, 3, 12)},
              "walk2": {"UpperTorso": (3, 5, -7), "LeftUpperArm": (-5, -32, -61), "LeftLowerArm": (-80, -3, -5), "LeftHand": (0, -19, 1), "RightUpperArm": (8, -1, 6),
                       "RightLowerArm": (-29, 1, 0), "RightHand": (-7, -11, -1), "LeftUpperLeg": (8, 4, 12), "LeftLowerLeg": (17, -8, -2),
                       "LeftFoot": (-22, -2, -17), "RightUpperLeg": (-42, 1, -8), "RightLowerLeg": (3, 5, -1), "RightFoot": (6, -2, 2)},
              "run1": {"UpperTorso": (5, -1, 14), "LeftUpperArm": (48, -10, -11), "LeftLowerArm": (-67, -5, -6), "LeftHand": (15, -7, -1), "RightUpperArm": (-2, 19, 23),
                       "RightLowerArm": (-106, 9, 6), "RightHand": (-30, 6, 3), "LeftUpperLeg": (-49, -6, -2), "LeftLowerLeg": (20, 4, 7),
                       "LeftFoot": (-13, 0, 0), "RightUpperLeg": (8, -5, -6), "RightLowerLeg": (67, 1, 8), "RightFoot": (33, -13, -5)},
              "run2": {"UpperTorso": (13, 11, -6), "LeftUpperArm": (-16, -25, -16), "LeftLowerArm": (-95, -8, -6), "LeftHand": (-14, -13, 2), "RightUpperArm": (25, 4, 8),
                       "RightLowerArm": (-69, 5, 6), "RightHand": (-41, 5, 4), "LeftUpperLeg": (-31, 6, 0), "LeftLowerLeg": (50, 12, 3),
                       "LeftFoot": (-28, -12, 1), "RightUpperLeg": (-60, 6, -9), "RightLowerLeg": (143, 6, 4), "RightFoot": (12, 13, 3)},
              "step": {"LeftUpperLeg": (-50, 0, 0), "LeftLowerLeg": (45, 0, 0), "RightUpperLeg": (32, 0, 0), "RightLowerLeg": (25, 0, 0),
                       "LeftUpperArm": (32, 0, 0), "RightUpperArm": (-32, 0, 0)},
              "run": {"LeftUpperLeg": (-75, 0, 0), "LeftLowerLeg": (75, 0, 0), "RightUpperLeg": (35, 0, 0), "RightLowerLeg": (80, 0, 0),
                      "LeftUpperArm": (45, 0, 0), "RightUpperArm": (-45, 0, 0), "UpperTorso": (8, 0, 0)},
              "cower": {"LeftUpperLeg": (-70, 0, 0), "LeftLowerLeg": (95, 0, 0), "RightUpperLeg": (-70, 0, 0), "RightLowerLeg": (95, 0, 0), "LeftFoot": (-25, 0, 0), "RightFoot": (-25, 0, 0),
                        "LeftUpperArm": (-120, 0, -20), "RightUpperArm": (-120, 0, 20), "LeftLowerArm": (-70, 0, 0), "RightLowerArm": (-70, 0, 0), "UpperTorso": (20, 0, 0), "Head": (10, 0, 0)}},
    "arm_turn": 9,                               # leaves them 21 degrees out; the build prints how close they come to him
    "points": {"HatAttachment": ("Head", (0, 0.08, 5.66)), "GripAttachment": ("Hand", (1.22, 0.33, 1.92)),
               "ShoulderAttachment": ("UpperArm", (0.47, 0.235, 3.44)),
               "BodyBackAttachment": ("UpperTorso", (0, 0.456, 3.00))},     # where his back is upright
    "root": {"size": [2.0, 2.0, 1.0], "centre": [0, 3.02, 0]},              # Roblox studs, HumanoidRootPart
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

        if (lo[2] + hi[2]) / 2 > 3.75:
            kind = "head"                        # hair and all, turning in the collar
            put(Head=1)
        elif hi[2] < 0.62 and lo[2] < 0.20:
            kind = "shoe"
            put(Foot=1)
        elif lo[0] > 0.20 and lo[2] < 2.45 and along[v].max() > 1.00:
            if along[v].max() > 1.45:
                kind = "hand"
                hand = ramp(along[v], 1.08, 1.24)
                put(LowerArm=1 - hand, Hand=hand)
            elif along[v].min() > 0.90:
                kind = "cuff"
                put(LowerArm=1)
            else:
                kind = "sleeve"
                fore = ramp(along[v], 0.39, 0.75)
                put(UpperArm=1 - fore, LowerArm=fore)
        elif lo[2] < 0.60:
            kind = "trousers"
            leg, shin = 1 - ramp(p[:, 2], 1.82, 2.16), 1 - ramp(p[:, 2], 0.96, 1.40)
            put(LowerTorso=1 - leg, UpperLeg=leg * (1 - shin), LowerLeg=leg * shin)
        else:
            kind = "jacket and shirt"            # everything on the chest bends the same way, so nothing slides apart
            low = 0.95 * (1 - ramp(p[:, 2], 2.34, 2.76))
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

    def sheet(name, rows, mat):
        """An open cloth: rows of points, all the same length, facing away from his middle."""
        bm = bmesh.new()
        vs = [[bm.verts.new(p) for p in row] for row in rows]
        for a, b in zip(vs, vs[1:]):
            for j in range(len(a) - 1):
                f = bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
                f.material_index = mat
        bm.normal_update()
        out = lambda c: c - Vector((0, 0.10, c.z))
        if sum(f.normal.dot(out(f.calc_center_median())) * f.calc_area() for f in bm.faces) < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        obj = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(obj)
        return obj

    # ------------------------------------------------------------ head and neck in one, and ears

    skull = stack([(3.420, 0, 0.128, -0.020, 0.235), (3.560, 0, 0.128, -0.026, 0.240), (3.660, 0, 0.128, -0.030, 0.245), (3.740, 0, 0.136, -0.062, 0.248),
                   (3.800, 0, 0.156, -0.122, 0.250), (3.900, 0, 0.204, -0.216, 0.264), (4.000, 0, 0.250, -0.262, 0.292), (4.100, 0, 0.288, -0.282, 0.330),
                   (4.200, 0, 0.320, -0.294, 0.370), (4.300, 0, 0.345, -0.300, 0.420), (4.400, 0, 0.362, -0.305, 0.465), (4.550, 0, 0.382, -0.310, 0.515),
                   (4.700, 0, 0.394, -0.312, 0.550), (4.850, 0, 0.400, -0.312, 0.570), (5.000, 0, 0.394, -0.300, 0.560), (5.100, 0, 0.375, -0.278, 0.530),
                   (5.200, 0, 0.330, -0.215, 0.470), (5.300, 0, 0.250, -0.110, 0.390), (5.360, 0, 0.170, 0.000, 0.300)], p=2.0)
    # the eyes are shallow lenses sunk into the face; e_x, e_f, e_u: across, forward and up
    out = math.radians(33)
    e_x, e_f, e_u = Vector((math.cos(out), math.sin(out), 0)), Vector((math.sin(out), -math.cos(out), 0)), Vector((0, 0, 1))
    eye_at = Vector((0.196, -0.255, 4.690))      # on the face
    eye_r, eye_c = (0.172, 0.084, 0.186), eye_at - e_f * 0.052
    dent = sm.Ellipsoid(eye_at + e_f * 0.110, (0.215, 0.128, 0.225), side=e_x)
    skull_f = Field(lambda P: smax(skull(P), -dent(P), 0.090), (-0.50, -0.42, 3.34), (0.50, 0.68, 5.46))
    face_f = Field(skull, *nowhere)              # the face without the sockets, to lay things on
    head = quads("Head", skull_f, 1050, SKIN, h=0.022)

    def on(field, x, z, lo=-1.4, hi=0.3):
        """Where a shape is, straight behind a point of the front view."""
        ys = np.linspace(lo, hi, 2401)
        inside = field(np.stack([np.full(2401, x), ys, np.full(2401, z)], 1)) < 0
        return np.array([x, ys[np.argmax(inside)], z])

    ear_c, ear_n = np.array((0.442, 0.412, 4.524)), np.array((0.76, -0.65, 0.03))
    ear = sm.Ellipsoid(ear_c, (0.092, 0.188, 0.196), axis=(0.03, 0.07, 1), side=ear_n)
    dish = sm.Ellipsoid(ear_c + ear_n * 0.140 + np.array((0.008, 0.008, 0.008)), (0.104, 0.128, 0.138), axis=(0.03, 0.07, 1), side=ear_n)
    ear_f = Field(lambda P: smax(ear(P), -dish(P), 0.040), (0.22, 0.20, 4.28), (0.66, 0.64, 4.76), sym=False)
    both(cull(quads("Ear", ear_f, 260, SKIN, h=0.014, tries=2), (skull_f, 0.03)))

    # ------------------------------------------------------------ hair: the sides and back, a lobe behind, and the quiff

    mass = stack([(4.092, 0, 0.215, 0.150, 0.418), (4.150, 0, 0.277, 0.100, 0.440), (4.220, 0, 0.324, 0.000, 0.480), (4.290, 0, 0.362, -0.050, 0.535),
                  (4.370, 0, 0.388, -0.100, 0.612), (4.450, 0, 0.412, -0.130, 0.662), (4.590, 0, 0.448, -0.170, 0.706), (4.710, 0, 0.485, -0.200, 0.720),
                  (4.890, 0, 0.535, -0.200, 0.700), (5.050, 0, 0.560, -0.200, 0.660), (5.200, 0, 0.535, -0.180, 0.580), (5.300, 0, 0.470, -0.100, 0.500),
                  (5.390, 0, 0.360, 0.000, 0.420)], p=2.1, k=0.05)
    lobe = sm.Ellipsoid((0.070, 0.462, 5.010), (0.440, 0.424, 0.450))

    # where he has no hair, seen from his left side (y, z): his face, down to the sideburn, round the ear and the jaw
    BARE = np.array([(-2.0, 3.0), (0.338, 3.0), (0.338, 4.33), (0.360, 4.45), (0.400, 4.58), (0.360, 4.67), (0.300, 4.68), (0.262, 4.62), (0.246, 4.565),
                     (0.215, 4.540), (0.175, 4.540), (0.150, 4.575), (0.143, 4.700), (0.138, 4.850), (0.105, 4.970), (0.080, 5.090), (0.092, 5.180),
                     (0.130, 5.235), (0.170, 5.262), (0.215, 5.330), (0.215, 6.0), (-2.0, 6.0)])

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

    under_quiff = lambda P: P[:, 2] - (5.250 + 0.50 * P[:, 0])                # the quiff lies on the back hair along this slope

    def hair_fn(P):
        rim = np.sqrt(((P[:, 1] - 0.12) / 0.59) ** 2 + ((P[:, 2] - 4.60) / 0.64) ** 2) - 1           # the edge of the side hair, seen from the side
        step = 0.014 * np.clip(rim * 0.6 / 0.030 + 0.5, 0, 1) * np.clip((np.abs(P[:, 0]) - 0.12) / 0.16, 0, 1) * np.clip((P[:, 2] - 4.50) / 0.10, 0, 1)
        return smax(smax(smin(mass(P) + step, lobe(P), 0.010), under_quiff(P), 0.12), bare(P), 0.050)

    hair_f = Field(hair_fn, (-0.66, 0.02, 3.98), (0.68, 0.96, 5.54), sym=False)
    hair = quads("Hair", hair_f, 2100, HAIR, h=0.023)

    ball = sm.Ellipsoid((-0.136, -0.020, 5.335), (0.500, 0.500, 0.340), axis=(-0.368, -0.215, 0.890), side=(0.925, 0, 0.379))
    tail = sm.Ellipsoid((-0.250, 0.250, 5.215), (0.390, 0.400, 0.270), axis=(-0.450, 0.200, 0.870), side=(0.89, 0, 0.460))     # its end, laid over the back of his head
    low_x = pchip([-0.70, -0.55, -0.45, -0.38, -0.30, -0.20, -0.10, 0.00, 0.10, 0.20, 0.40], [4.930, 4.945, 4.975, 5.015, 5.080, 5.155, 5.220, 5.262, 5.275, 5.266, 5.250])

    def quiff_fn(P):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        back = np.clip((y - 0.08) / 0.24, 0, 1)
        low = low_x(x) * (1 - back) + (5.130 + 0.55 * x) * back
        return smax(smin(ball(P), tail(P), 0.12), low - z, 0.090)

    quiff_f = Field(quiff_fn, (-0.76, -0.64, 4.76), (0.48, 0.78, 5.80), sym=False)
    quiff = quads("Quiff", quiff_f, 1150, HAIR, h=0.026)

    # ------------------------------------------------------------ face

    nose = sm.Cone((0, -0.480, 4.413), (0, -0.240, 4.424), 0.163, 0.142)
    nose_f = Field(nose, (-0.22, -0.72, 4.20), (0.22, -0.04, 4.62))
    parts.append(cull(quads("Nose", nose_f, 300, NOSE, h=0.017, tries=2), (skull_f, 0.02)))

    def lens(u, f, w):
        """A point of the unit ball -> on the eyeball."""
        return eye_c + e_x * (u * eye_r[0]) + e_f * (f * eye_r[1]) + e_u * (w * eye_r[2])

    rings = []
    for ang in map(math.radians, (102, 88, 74, 60, 45, 30, 15)):
        rings.append([lens(math.sin(ang) * math.cos(2 * math.pi * i / 24), math.cos(ang), math.sin(ang) * math.sin(2 * math.pi * i / 24)) for i in range(24)])
    both(cull(ds.loft("Eye", rings, [WHITE] * 6, start=None, end=lens(0, 1, 0)), (skull_f, 0.03)))

    def on_eye(x, z, lift):
        """The front of the eyeball at this x and z, seen from the front."""
        o = Vector((x, 0, z)) - eye_c
        a = [Vector((0, 1, 0)).dot(e) / r for e, r in zip((e_x, e_f, e_u), eye_r)]
        b = [o.dot(e) / r for e, r in zip((e_x, e_f, e_u), eye_r)]
        A, B, C = sum(i * i for i in a), sum(i * j for i, j in zip(a, b)), sum(j * j for j in b) - 1
        q = Vector((x, (-B - math.sqrt(max(B * B - A * C, 0.0))) / A, z))
        n = sum((e * ((q - eye_c).dot(e) / r ** 2) for e, r in zip((e_x, e_f, e_u), eye_r)), Vector())
        return q + n.normalized() * lift

    def dot(name, cx, cz, rx, rz, lift, mat, segs):
        """An oval spot lying on the eyeball, with a small rim so it never floats."""
        rings = [[on_eye(cx + rx * k * math.cos(2 * math.pi * i / segs), cz + rz * k * math.sin(2 * math.pi * i / segs),
                         lift * rim) for i in range(segs)] for k, rim in ((1.02, -1.0), (0.96, 1.0), (0.55, 1.0))]
        return ds.loft(name, rings, [mat] * 2, start=None, end=on_eye(cx, cz, lift))

    def on_right(obj):
        """The piece made for his left eye, moved to his right one."""
        parts.append(mirrored(obj))
        bpy.data.objects.remove(obj)

    parts.append(dot("Pupil", 0.145, 4.716, 0.066, 0.083, 0.007, PUPIL, 20))
    on_right(dot("Pupil", 0.130, 4.716, 0.066, 0.083, 0.007, PUPIL, 20))
    parts.append(dot("Glint", 0.166, 4.756, 0.014, 0.017, 0.011, WHITE, 10))           # the same side on both, as light is
    on_right(dot("Glint", 0.110, 4.756, 0.014, 0.017, 0.011, WHITE, 10))

    # thick worried eyebrows, his left one raised
    for name, side, line in (("BrowRight", -1, [(0.092, 4.996), (0.175, 4.966), (0.262, 4.948), (0.342, 4.934)]),
                             ("BrowLeft", 1, [(0.104, 5.058), (0.172, 5.046), (0.255, 5.008), (0.336, 4.948)])):
        pts = [on(face_f, x, z) + np.array([0.012 * (x > 0.3), -0.012 * (x < 0.3), 0]) for x, z in line]
        parts.append(tube(name, [(p[0] * side, p[1], p[2]) for p in pts], [0.055, 0.060, 0.058, 0.044], (0, 1, 0.2), 12, mat=BROW, flat=0.72))

    pts = [on(face_f, x, z) for x, z in ((0.0, 4.153), (0.050, 4.148), (0.090, 4.132), (0.114, 4.108))]
    pts = [(-p[0], p[1], p[2]) for p in pts[:0:-1]] + [tuple(p) for p in pts]
    parts.append(tube("Mouth", pts, [0.006, 0.009, 0.010, 0.010, 0.010, 0.009, 0.006], (0, 1, 0), 8, mat=MOUTH, flat=0.70))

    # ------------------------------------------------------------ the open jacket: a solid body with a slot down the front

    edge_x, front_y = pchip(EDGE_Z, EDGE_X), pchip(FRONT_Z, FRONT_Y)
    rows = []
    for z, hw, yb in COAT:                               # the front that puts the open edge where the sheet has it
        r = (1 - min(min(float(edge_x(z)), 0.115 if z < 2.45 else 1.0) / hw, 0.9) ** 2.2) ** (1 / 2.2)
        rows.append((z, 0, hw, (2 * float(front_y(z)) - yb * (1 - r)) / (1 + r), yb))
    body = stack(rows, p=2.2)
    s0, arm_v = np.array(SHOULDER), np.array(ARM) / np.linalg.norm(ARM)
    slope = sm.Cone((0.210, 0.170, 3.385), (0.385, 0.230, 3.312), 0.135, 0.137, flat=1.12)

    shell_fn = lambda P: smin(body(P), slope(P), 0.06)

    def coat_fn(P):
        slot = smax(np.abs(P[:, 0]) - edge_x(P[:, 2]), P[:, 1] + 0.02, 0.02)
        return smax(smax(shell_fn(P), -slot, 0.030), 2.128 - P[:, 2], 0.030)

    shell_f, coat_f = Field(shell_fn, *nowhere), Field(coat_fn, *nowhere)
    half_w, back_y = pchip([c[0] for c in COAT], [c[1] for c in COAT]), pchip([c[0] for c in COAT], [c[2] for c in COAT])
    front_c = pchip([r[0] for r in rows], [r[3] for r in rows])
    heights = [2.124, 2.131, 2.146, 2.168, 2.200, 2.245, 2.305, 2.380, 2.460, 2.550, 2.660, 2.780, 2.890, 2.980, 3.060, 3.130, 3.195, 3.255,
               3.310, 3.360, 3.410, 3.470, 3.535]
    grid = []
    for z in heights:
        w, c, h = float(half_w(z)), (float(front_c(z)) + float(back_y(z))) / 2, (float(back_y(z)) - float(front_c(z))) / 2
        k = 0.968 if z == heights[0] else 0.992 if z == heights[1] else 1.0     # the hem turns under
        a0 = math.asin(min(float(edge_x(z)) / w, 0.95) ** 1.1)
        row = []
        for i in range(23):
            a = a0 + (math.pi - a0) * (i / 22) ** 0.94
            row.append((w * k * abs(math.sin(a)) ** (1 / 1.1) if i < 22 else 0.0, c - h * k * math.copysign(abs(math.cos(a)) ** (1 / 1.1), math.cos(a)), z))
        if z > 3.0:                                      # out onto the shoulders: straight out until the cloth ends
            k = np.linspace(0.6, 2.2, 1601)
            for i, (x, y, _) in enumerate(row[1:], 1):
                q = np.stack([x * k, c + (y - c) * k, np.full(1601, z)], 1)
                far = k[np.nonzero(shell_f(q) < 0)[0][-1]]
                row[i] = (x * far, c + (y - c) * far, z)
        grid.append([Vector(q) for q in row])
    for row in grid:                                     # the front edge turns back towards the shirt
        e, n = row[0], (row[1] - row[0]).normalized()
        row[0] = e + n * 0.012 + Vector((0, 0.001, 0))
        row[:0] = [e + Vector((0.020, 0.075, 0)), e + Vector((0.003, 0.022, 0)), e + Vector((0.002, 0.006, 0))]
    under = [Vector((q.x * 0.90, 0.10 + (q.y - 0.10) * 0.90, q.z + 0.050)) for q in grid[0]]
    both(sheet("Jacket", [under] + grid, SUIT))

    # ------------------------------------------------------------ the shirt front

    shirt_y = pchip([2.44, 2.60, 2.80, 3.00, 3.10, 3.20, 3.30, 3.40, 3.50, 3.60], [-0.238, -0.224, -0.200, -0.175, -0.158, -0.132, -0.100, -0.068, -0.042, -0.030])

    def shirt_at(x, z):
        e = float(edge_x(z))
        return Vector((x, float(shirt_y(z)) + (float(front_y(z)) + 0.022 - float(shirt_y(z))) * (x / e) ** 2, z))

    grid = []
    for z in np.linspace(2.46, 3.56, 13):
        grid.append([shirt_at(t * (float(edge_x(z)) + 0.035), z) for t in (-1, -0.8, -0.55, -0.28, 0, 0.28, 0.55, 0.8, 1)])
    parts.append(sheet("Shirt", grid, SHIRT))

    # ------------------------------------------------------------ lapels and the jacket's collar

    def cloth(x, z, lift):
        """A point on the front of the jacket, lifted off it."""
        q = on(shell_f, x, z)
        e = np.eye(3) * 2e-3
        n = Vector(shell_f(q + e) - shell_f(q - e)).normalized()
        return Vector(q) + n * lift

    lapel_z = [3.362, 3.332, 3.296, 3.262, 3.180, 3.080, 2.980, 2.890, 2.815, 2.765, 2.735]
    lapel_x = [0.262, 0.302, 0.336, 0.328, 0.298, 0.262, 0.227, 0.196, 0.169, 0.150, 0.136]
    rows = []
    for z, xo in zip(lapel_z, lapel_x):
        xi, k = float(edge_x(z)) - 0.003, min(1.0, max(0.0, (z - 2.735) / 0.08))                 # it runs out flat at its lower end
        w = xo - xi
        rows.append([cloth(xi + 0.015, z, -0.040), cloth(xi, z, 0.002), cloth(xi + min(0.012, w * 0.2), z, 0.003 + 0.015 * k),
                     cloth(xi + w * 0.5, z, 0.003 + 0.020 * k), cloth(xo - min(0.012, w * 0.2), z, 0.003 + 0.018 * k), cloth(xo, z, 0.008 * k),
                     cloth(xo - min(0.008, w * 0.1), z, -0.025)])
    both(ds.loft("Lapel", rows, [SUIT] * (len(rows) - 1)))

    tops = [cloth(0.156, 3.362, 0.018), cloth(0.160, 3.430, 0.018)]
    tops += [Vector(q) for q in ((0.176, 0.006, 3.520), (0.208, 0.080, 3.590), (0.208, 0.170, 3.628), (0.160, 0.255, 3.640), (0.085, 0.300, 3.643), (0.0, 0.312, 3.643))]
    lows = [(0.258, -0.020, 3.366), (0.312, 0.010, 3.384), (0.334, 0.060, 3.428), (0.334, 0.140, 3.462), (0.296, 0.240, 3.484), (0.208, 0.320, 3.492),
            (0.106, 0.355, 3.494), (0.0, 0.365, 3.494)]
    lows = [Vector(q) for q in shell_f.project(lows, 6)]
    lows[-1].x = 0.0
    flap = []
    for t, b in zip(ds.spline(tops, 3), ds.spline(lows, 3)):
        outward = Vector((t.x + b.x, t.y + b.y - 0.24, 0.45)).normalized()
        m = (t + b) / 2 + outward * 0.022
        flap.append([t - outward * 0.035, t + outward * 0.006, m + outward * 0.008, b + outward * 0.026,
                     b + outward * 0.010 - Vector((0, 0, 0.012)), b - outward * 0.030])
    both(ds.loft("CoatCollar", flap, [SUIT] * (len(flap) - 1), end=None))

    # ------------------------------------------------------------ shirt collar and tie

    tops = [(0.004, -0.058, 3.556), (0.074, -0.026, 3.606), (0.128, 0.034, 3.660), (0.148, 0.110, 3.690), (0.134, 0.196, 3.704), (0.076, 0.250, 3.712), (0.0, 0.264, 3.714)]
    lows = [(0.138, -0.076, 3.408), (0.178, -0.030, 3.470), (0.194, 0.040, 3.530), (0.198, 0.120, 3.566), (0.176, 0.220, 3.594), (0.098, 0.286, 3.606), (0.0, 0.302, 3.608)]
    flap = []
    for t, b in zip(ds.spline(tops, 3), ds.spline(lows, 3)):
        outward = Vector((t.x + b.x, t.y + b.y - 0.20, 0.30)).normalized()
        m = (t + b) / 2 + outward * 0.010
        flap.append([t - outward * 0.030, t + outward * 0.010, m + outward * 0.010, b + outward * 0.014, b + outward * 0.002 - Vector((0, 0, 0.010)), b - outward * 0.035])
    both(ds.loft("ShirtCollar", flap, [SHIRT] * (len(flap) - 1), end=None))

    rows = []
    for z, w, f, b in ((3.388, 0.057, -0.146, -0.060), (3.404, 0.066, -0.156, -0.050), (3.440, 0.083, -0.158, -0.030), (3.480, 0.094, -0.146, -0.015),
                       (3.516, 0.090, -0.126, 0.000), (3.544, 0.074, -0.104, 0.005), (3.560, 0.050, -0.082, 0.005)):
        c, h, ring = (f + b) / 2, (b - f) / 2, []
        for i in range(26):
            ca, sa = math.cos(2 * math.pi * i / 26), math.sin(2 * math.pi * i / 26)
            ring.append(Vector((w * math.copysign(abs(ca) ** 0.8, ca), c + h * math.copysign(abs(sa) ** 0.8, sa), z - 0.10 * (h * sa))))
        rows.append(ring)
    parts.append(ds.loft("Knot", rows, [TIE] * 6, start=(0, -0.100, 3.384), end=(0, -0.045, 3.566)))
    tie_y = pchip([2.36, 2.45, 2.55, 2.70, 2.80, 2.90, 3.00, 3.10, 3.20, 3.30, 3.42], [-0.288, -0.300, -0.304, -0.296, -0.282, -0.266, -0.250, -0.228, -0.200, -0.164, -0.120])
    rows = []
    for z, w in ((3.420, 0.050), (3.360, 0.058), (3.260, 0.076), (3.140, 0.093), (3.000, 0.108), (2.860, 0.121), (2.720, 0.134), (2.600, 0.145), (2.548, 0.147),
                 (2.520, 0.128), (2.470, 0.084), (2.420, 0.040), (2.394, 0.016)):
        thick, ring = 0.050 * min(1.0, 0.35 + w / 0.10), []
        for t, l in ((-1, 0.10), (-0.94, 0.62), (-0.70, 0.88), (-0.35, 0.98), (0, 1.0), (0.35, 0.98), (0.70, 0.88), (0.94, 0.62), (1, 0.10)):
            ring.append(Vector((t * w, float(tie_y(z)) + thick * (1 - l), z)))
        deep = max(float(shirt_y(z)) + 0.012, float(tie_y(z)) + thick * 1.2) if z > 2.56 else float(tie_y(z)) + thick * 1.2        # down to the shirt
        ring += [Vector((w * 0.94, deep, z)), Vector((-w * 0.94, deep, z))]
        rows.append(ring)
    parts.append(ds.loft("Tie", rows, [TIE] * (len(rows) - 1), start=None, end=(0, float(tie_y(2.38)) + 0.015, 2.378)))

    # ------------------------------------------------------------ sleeves, cuffs and hands

    across = np.cross((0, 1, 0), arm_v)
    across = across / np.linalg.norm(across)
    back = np.cross(arm_v, across)

    def along(d, r, ry, segs=20):
        return ds.ellipse_ring(s0 + arm_v * d, -across, back if back[1] > 0 else -back, r, ry, segs)

    ends = [(0.020 - 0.150 * math.sin(a), 0.150 * math.cos(a)) for a in map(math.radians, (72, 48, 24, 0))]
    tube_ = [(d, r, r * 1.16) for d, r in ends] + [(0.150, 0.149, 0.175), (0.290, 0.152, 0.177), (0.400, 0.155, 0.178), (0.490, 0.158, 0.179), (0.570, 0.161, 0.180),
                                                  (0.650, 0.164, 0.182), (0.760, 0.168, 0.185), (0.900, 0.173, 0.189)]
    hem_ = [(1.040, 0.177, 0.192), (1.060, 0.173, 0.188), (1.065, 0.160, 0.175), (1.020, 0.135, 0.150)]
    both(ds.loft("Sleeve", [along(*r) for r in tube_ + hem_], [SUIT] * (len(tube_) + 3), start=tuple(s0 - arm_v * 0.132), end=None))
    cuff = [(1.020, 0.145, 0.162), (1.066, 0.160, 0.177), (1.110, 0.166, 0.184), (1.140, 0.165, 0.183), (1.150, 0.152, 0.170), (1.105, 0.118, 0.136)]
    both(ds.loft("Cuff", [along(*r) for r in cuff], [SHIRT] * 5, start=None, end=None))

    # the teller's hand, a little larger, with the thumb further out: her wrist and his are the fixed points
    G, wrist = 1.08, s0 + arm_v * 1.10 - np.array((0, 0.015, 0))
    at = lambda x, y, z: wrist + np.array((x, y, z)) * G
    limb = [(sm.Cone(s0 + arm_v * 1.00, wrist, 0.116, 0.124, flat=1.14), 0.0),
            (sm.Cone(at(0.020, 0, -0.034), at(0.145, 0.006, -0.185), 0.124, 0.160, flat=1.40), 0.05),
            (sm.Ellipsoid(at(0.206, 0.012, -0.244), np.array((0.160, 0.256, 0.212)) * G, axis=(0.62, 0, -0.785), side=(0.785, 0, 0.62)), 0.06)]
    fingers = [((0.176, -0.140, -0.270), (0.204, -0.152, -0.576), 0.096, 0.090), ((0.256, 0.026, -0.280), (0.294, 0.030, -0.588), 0.096, 0.090),
               ((0.320, 0.184, -0.262), (0.384, 0.200, -0.518), 0.092, 0.085)]
    fingers = [sm.Cone(at(*p), at(*q), a * G, b * G) for p, q, a, b in fingers]
    thumb = [sm.Cone(at(0.060, -0.080, -0.130), at(-0.065, -0.165, -0.262), 0.112 * G, 0.098 * G),
             sm.Cone(at(-0.065, -0.165, -0.262), at(-0.112, -0.200, -0.398), 0.098 * G, 0.092 * G)]

    def hand_fn(P):
        d = None
        for shape, k in limb:
            d = shape(P) if d is None else smin(d, shape(P), max(k, 1e-3))
        f = np.full(len(P), 10.0)
        for finger in fingers:
            f = smin(f, finger(P), 0.004)
        q = P - s0
        out_ = q @ arm_v
        wrist_ = np.hypot(q @ across, (q @ back) / 1.13) - (0.126 + 1.6 * np.clip(out_ - 1.150, 0, None) + 14 * np.clip(out_ - 1.150, 0, None) ** 2)          # no wider than the cuff until it is out of it
        return smax(smin(smin(d, f, 0.030), smin(thumb[0](P), thumb[1](P), 0.03), 0.042), wrist_, 0.030)

    hand = quads("Hand", Field(hand_fn, (0.66, -0.12, 1.54), (1.60, 0.74, 2.56), sym=False), 1050, SKIN, h=0.015, tries=5)
    cull(hand, (Field(lambda P: (P - s0) @ arm_v - 1.035, *nowhere, sym=False), 0.0))
    both(hand)

    # ------------------------------------------------------------ trousers and shoes

    hips = stack([(2.000, 0, 0.345, -0.130, 0.270), (2.060, 0, 0.362, -0.160, 0.300), (2.140, 0, 0.368, -0.188, 0.330), (2.250, 0, 0.370, -0.204, 0.355),
                  (2.400, 0, 0.365, -0.204, 0.355), (2.560, 0, 0.345, -0.180, 0.340)], p=2.3, k=0.05)
    leg = stack([(0.280, 0.334, 0.219, -0.102, 0.475), (0.500, 0.328, 0.213, -0.102, 0.460), (0.750, 0.304, 0.203, -0.100, 0.415), (1.000, 0.281, 0.194, -0.101, 0.370),
                 (1.250, 0.259, 0.186, -0.110, 0.330), (1.500, 0.238, 0.178, -0.122, 0.295), (1.750, 0.221, 0.169, -0.134, 0.275), (2.000, 0.208, 0.160, -0.143, 0.270),
                 (2.300, 0.200, 0.160, -0.150, 0.270)], p=2.4)
    hem_z = lambda P: 0.350 + 0.119 * (np.abs(P[:, 0]) - 0.12) + 0.0702 * (0.47 - P[:, 1])                  # higher over the shoe, lower at the heel
    trousers_f = Field(lambda P: smax(smin(hips(P), leg(P), 0.018), hem_z(P) - 0.060 - P[:, 2], 0.012), (-0.62, -0.28, 0.20), (0.62, 0.54, 2.64))
    trousers = quads("Trousers", trousers_f, 1050, TROUSERS, h=0.022)
    bm = bmesh.new()
    bm.from_mesh(trousers.data)
    for sx in (1, -1):
        faces = [f for f in bm.faces if f.calc_center_median().x * sx > 0 and f.calc_center_median().z < 0.9]
        geom = list({v for f in faces for v in f.verts}) + list({e for f in faces for e in f.edges}) + faces
        bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-4, plane_co=(0.12 * sx, 0.47, 0.350), plane_no=(-0.119 * sx, 0.0702, 1.0), clear_inner=True)
    rim = [e for e in bm.edges if e.is_boundary and max(v.co.z for v in e.verts) < 0.8]
    for k, up in ((0.982, -0.009), (0.900, 0.012)):
        new = bmesh.ops.extrude_edge_only(bm, edges=rim)["geom"]
        for v in new:
            if isinstance(v, bmesh.types.BMVert):
                c = Vector((math.copysign(0.3315, v.co.x), 0.183, v.co.z))
                v.co = c + (v.co - c) * k + Vector((0, 0, up))
        rim = [e for e in new if isinstance(e, bmesh.types.BMEdge)]
    for f in bm.faces:
        f.material_index = TROUSERS
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(trousers.data)
    bm.free()

    turn = math.radians(31)
    toe, side = np.array((math.sin(turn), -math.cos(turn), 0)), np.array((math.cos(turn), math.sin(turn), 0))
    centre, half_l, half_w = np.array((0.506, -0.012, 0.0)), 0.600, 0.294

    ankle = stack([(0.120, 0.336, 0.196, -0.070, 0.445), (0.280, 0.334, 0.202, -0.080, 0.452), (0.470, 0.330, 0.198, -0.085, 0.445)], p=2.3)

    def shoe_fn(P):                              # the shoe, and the part of it inside the trouser leg
        q = P - centre
        l, w, z = q @ toe / half_l, q @ side / half_w, P[:, 2] - 0.06
        top = np.interp(l, [-1, -0.55, -0.10, 0.25, 0.60, 1], [0.350, 0.360, 0.385, 0.395, 0.415, 0.415])
        up_, down = np.maximum(z, 0) / top, np.maximum(-z, 0) / 0.22
        r = np.maximum((np.abs(l) ** 3.0 + np.abs(w) ** 2.5 + up_ ** 2.05 + down ** 2.4) ** (1 / 2.3), 1e-3)
        rad = np.maximum(np.linalg.norm(np.stack([l * half_l, w * half_w, z]), axis=0), 1e-3)
        return smax(smin(rad * (1 - 1 / r), ankle(P), 0.045), -P[:, 2], 0.036)

    shoe_f = Field(shoe_fn, (0.02, -0.72, -0.06), (1.04, 0.70, 0.58), sym=False)
    shoe = quads("Shoe", shoe_f, 520, SHOE, h=0.018)

    def sole_ring(k, z, segs=32):
        ring = []
        for i in range(segs):
            ca, sa, lo, hi = abs(math.cos(2 * math.pi * i / segs)), abs(math.sin(2 * math.pi * i / segs)), 0.5, 2.0
            for _ in range(30):                  # how far out the edge is this way
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if (mid * ca) ** 3.0 + (mid * sa) ** 2.5 < 1 else (lo, mid)
            ring.append(Vector(centre + toe * (lo * k * math.cos(2 * math.pi * i / segs) * half_l) + side * (lo * k * math.sin(2 * math.pi * i / segs) * half_w) + np.array((0, 0, z))))
        return ring

    both(ds.loft("Sole", [sole_ring(*r) for r in ((0.968, 0.0), (0.998, 0.014), (1.008, 0.060), (1.006, 0.100), (0.990, 0.112), (0.930, 0.114))], [SHOE] * 5, end=None))

    # ------------------------------------------------------------ hide what is buried, then one mesh

    cull(head, (hair_f, 0.05), (quiff_f, 0.05), (Field(lambda P: P[:, 2] - 3.44, *nowhere), 0.0))
    cull(hair, (skull_f, 0.06), (quiff_f, 0.05))
    cull(quiff, (hair_f, 0.05), (skull_f, 0.05))
    for o in parts:
        if o.name.startswith("Ear"):
            cull(o, (hair_f, 0.03))
        elif o.name.startswith("Brow"):
            cull(o, (face_f, 0.012))
    cull(trousers, (coat_f, 0.10), (shoe_f, 0.12))
    cull(shoe, (trousers_f, 0.09), (Field(lambda P: P[:, 2] - 0.095, *nowhere), 0.0))
    parts.extend((head, hair, quiff, trousers))
    both(shoe)

    # how far the hands may come down: the arm turned about the shoulder
    arm_co = np.concatenate([sm._get_co(o) for o in parts if o.name in ("Hand", "Sleeve", "Cuff")])
    arm_co = arm_co[(arm_co - s0) @ arm_v > 0.50]
    for t in (0, 6, 8, 10, 12, 15, 18):
        a = math.radians(t)
        q = arm_co - s0
        q = np.stack([q[:, 0] * math.cos(a) + q[:, 2] * math.sin(a), q[:, 1], -q[:, 0] * math.sin(a) + q[:, 2] * math.cos(a)], 1) + s0
        print(f"[make] arm {30 - t} degrees out: {min(coat_f(q).min(), trousers_f(q).min()):.3f} studs clear")

    for o in parts:
        print(f"[make] {o.name}: {ds.tris(o)} triangles")
    mats = materials(ds)
    for o in parts:                              # joining keeps each face's slot only if every part has the slots
        ds.set_materials(o, mats)
    him = ds.join(parts, "Businessman")
    ds.smooth(him, 50)

    def detail(face_):
        """Texture space by what players look at: the face most, the soles least."""
        c_, m = face_.center, face_.material_index
        if m == SKIN and c_.z > 3.6 and c_.y < 0.1:
            return 1.5
        if m in (WHITE, PUPIL, MOUTH, NOSE, BROW, TIE):
            return 1.5
        if m == SKIN and abs(c_.x) > 0.66 and c_.z < 2.6:                       # a hand in three patches, so none can fold over itself
            if abs(c_.x) < 0.94 and c_.z < 2.13:
                return 0.92                      # the thumb
            return 0.93 if face_.normal.x * math.copysign(0.861, c_.x) + face_.normal.z * 0.505 > 0 else 0.9
        if c_.z < 0.03 and face_.normal.z < -0.8:
            return 0.25
        return 0.9

    ds.unwrap_weighted(him, detail, size=TEX_SIZE)
    return him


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

    skin = ds.Graph("Skin")
    bowl = [skin.maprange(v, c - r, c + r, -1.0, 1.0, clamp=False) for v, c, r in ((skin.math("ABSOLUTE", skin.x), 0.490, 0.095), (skin.y, 0.385, 0.095), (skin.z, 4.536, 0.125))]
    far = skin.math("ADD", skin.math("ADD", *(skin.math("MULTIPLY", v, v) for v in bowl[:2])), skin.math("MULTIPLY", bowl[2], bowl[2]))
    shaded(skin, skin.mix("#ffc592", "#f7b17c", skin.maprange(far, 1.10, 0.30)), 0.85, "#efad84", 0.09)

    # the hair: a touch lighter on top, darker at the nape
    hair = ds.Graph("Hair")
    tone = hair.mix("#4b2818", "#5f3624", hair.maprange(hair.z, 4.30, 5.50))
    ry, rz = hair.maprange(hair.y, 0.12, 0.71, 0.0, 1.0, clamp=False), hair.maprange(hair.z, 4.60, 5.24, 0.0, 1.0, clamp=False)
    rim = hair.math("SQRT", hair.math("ADD", hair.math("MULTIPLY", ry, ry), hair.math("MULTIPLY", rz, rz)))
    line = hair.maprange(hair.math("ABSOLUTE", hair.math("SUBTRACT", rim, 1.0)), 0.034, 0.008)               # the crease between the side hair and the lobe
    for fade in (hair.maprange(hair.x, 0.22, 0.36), hair.maprange(hair.z, 4.50, 4.66), hair.maprange(hair.y, 0.15, 0.24)):
        line = hair.math("MULTIPLY", line, fade)
    shaded(hair, hair.mix(tone, "#2f1509", hair.math("MULTIPLY", line, 0.85)), 0.80, "#8a6a5e", 0.16)

    # hardly any shadow between arm and jacket: it would stay behind as a smudge when he lifts the arm
    suit = ds.Graph("Suit")
    beside = suit.math("MULTIPLY", suit.maprange(suit.math("ABSOLUTE", suit.x), 0.30, 0.38), suit.maprange(suit.z, 3.30, 3.16))
    shaded(suit, "#0650dc", 0.85, "#7f8fc4", 0.08, keep=suit.math("SUBTRACT", 1.0, suit.math("MULTIPLY", beside, 0.92)))

    # two white stripes across the tie, rising to his left
    tie = ds.Graph("Tie")
    up = tie.math("SUBTRACT", tie.z, tie.math("MULTIPLY", tie.x, 0.60))
    stripe = lambda c: tie.maprange(tie.math("ABSOLUTE", tie.math("SUBTRACT", up, c)), 0.061, 0.057)
    shaded(tie, tie.mix("#fb2a18", "#faf5f1", tie.math("ADD", stripe(2.981), stripe(2.702))), 0.70, "#c88a86", 0.07)

    # the shoe's sole: a thin dark line above it
    shoe = ds.Graph("Shoe")
    welt = shoe.maprange(shoe.math("ABSOLUTE", shoe.math("SUBTRACT", shoe.z, 0.112)), 0.011, 0.004)
    shaded(shoe, shoe.mix("#262423", "#121010", welt), 0.60, "#8a8a90")

    return [skin.mat, flat("Nose", "#ffa068", 0.80, "#ee9a70", 0.10), flat("White", "#fbf9f7", 0.35, "#ddd3cf", 0.05), flat("Pupil", "#33190f", 0.35, "#ffffff", 0.02),
            flat("Mouth", "#c27a4a", 0.85, "#ffffff", 0.02), hair.mat, flat("Brow", "#57311f", 0.80, "#ffffff", 0.02), suit.mat,
            flat("Trousers", "#0549cf", 0.85, "#7f8fc4", 0.12), flat("Shirt", "#f8f5f3", 0.85, "#c4bcc2", 0.10), tie.mat, shoe.mat]
