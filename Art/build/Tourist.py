"""The tourist, a bank customer: 5 studs to the top of his straw hat, facing -Y, in the reference's A-pose.

    py -3 Art/kit/make.py Tourist [--bake]

Measured from Vault/Reference Images/characters/civilian_tourist.png (140 pixels a stud, front, side and back view).
Skin, hair, shirt, shorts and socks are distance fields turned into even quads (kit/human.py); hat, sleeves, collar, soles
and straps are lofts. The mouth is cut out of the head, with teeth and tongue inside. The flowers on his shirt are one
painted picture, laid on from the front, the back and the sides. Mirrored left to right, except the glint in his eyes.
"""
import math
import os

TEX_SIZE = 1024
PREVIEW_RES = (1000, 1000)

(SKIN, NOSE, WHITE, IRIS, PUPIL, MOUTH, TEETH, TONGUE, HAIR, BROW, SHIRT, SLEEVE, HAT, BAND, SHORTS, SOCK, SANDAL) = range(17)

SHOULDER, ELBOW, WRIST = (0.800, 0.150, 2.900), (1.204, 0.150, 2.456), (1.400, 0.160, 2.040)       # the forearm hangs steeper than the sleeve
_len = math.dist(SHOULDER, WRIST)
ARM = tuple((w - s) / _len for s, w in zip(SHOULDER, WRIST))
_up = math.dist(SHOULDER, ELBOW)
UPPER = tuple((e - s) / _up for s, e in zip(SHOULDER, ELBOW))

# the shirt: height, middle, half width, front, back
BODY = [(1.380, 0, 0.980, -1.120, 0.930), (1.460, 0, 1.015, -1.165, 0.955), (1.550, 0, 1.056, -1.203, 0.985), (1.650, 0, 1.085, -1.235, 1.005),
        (1.780, 0, 1.092, -1.250, 1.010), (1.920, 0, 1.090, -1.255, 1.010), (2.050, 0, 1.072, -1.250, 1.000), (2.180, 0, 1.040, -1.225, 0.985),
        (2.300, 0, 1.000, -1.180, 0.965), (2.420, 0, 0.955, -1.120, 0.940), (2.540, 0, 0.908, -1.040, 0.912), (2.660, 0, 0.862, -0.935, 0.880),
        (2.760, 0, 0.825, -0.830, 0.845), (2.860, 0, 0.790, -0.715, 0.805), (2.950, 0, 0.745, -0.600, 0.770), (3.040, 0, 0.690, -0.485, 0.730),
        (3.120, 0, 0.620, -0.385, 0.685), (3.200, 0, 0.530, -0.280, 0.620), (3.270, 0, 0.420, -0.170, 0.520), (3.310, 0, 0.320, -0.080, 0.420)]

# the flowers: middle x and z, half width and height, turn, and how far the cloth faces outwards and upwards there (in
# degrees); the same on his right
FRONT = [(0.480, 2.662, 0.306, 0.282, 2, 6, 14), (0.550, 1.955, 0.350, 0.338, -3, 18, 0)]
BACK = [(0.495, 2.770, 0.330, 0.318, 4, 16, 12), (0.535, 1.960, 0.350, 0.338, -3, 18, 0)]

# ---------------------------------------------------------------- the R15 rig (kit/rig15.py), in the A-pose above

RIG = {
    "joints": {"LowerTorso": (0, 0.0, 1.50), "UpperTorso": (0, 0.0, 1.76), "Head": (0, 0.08, 3.26),
               "UpperArm": SHOULDER, "LowerArm": ELBOW, "Hand": WRIST,
               "UpperLeg": (0.465, 0.02, 1.36), "LowerLeg": (0.460, 0.14, 0.92), "Foot": (0.455, 0.06, 0.42)},
    # walk* and run*: real moments of Roblox's clips 507777826 and 507767714, turned into Blender's axes. He needs WideArms:
    # with the newer clips his hands swing up to 0.25 studs into his belly, with these never
    "poses": {"walk1": {"UpperTorso": (17, -1, 2), "Head": (-20, 0, -4), "LeftUpperArm": (16, -12, -10), "LeftLowerArm": (-37, 2, 1), "LeftHand": (0, 0, 0), "RightUpperArm": (-10, 14, 6),
                        "RightLowerArm": (-27, 1, 2), "RightHand": (0, 0, 0), "LeftUpperLeg": (-95, -1, 5), "LeftLowerLeg": (71, 0, 0), "LeftFoot": (-1, 2, -1),
                        "RightUpperLeg": (7, 6, -4), "RightLowerLeg": (14, 0, 0), "RightFoot": (-2, 1, -3)},
              "run1": {"UpperTorso": (6, 1, -4), "Head": (-10, 4, 4), "LeftUpperArm": (-25, -9, -8), "LeftLowerArm": (-64, 0, 0), "LeftHand": (0, 0, 0), "RightUpperArm": (33, 11, 8),
                        "RightLowerArm": (-25, 0, 0), "RightHand": (0, 0, 0), "LeftUpperLeg": (52, -1, -7), "LeftLowerLeg": (49, 0, 0), "LeftFoot": (-1, 2, -1),
                        "RightUpperLeg": (-54, -7, -10), "RightLowerLeg": (14, 0, 0), "RightFoot": (8, -2, 0)},
              "run2": {"UpperTorso": (16, 0, 1), "Head": (-22, 0, 0), "LeftUpperArm": (-6, -11, -8), "LeftLowerArm": (-17, 2, -1), "LeftHand": (0, 0, 0), "RightUpperArm": (8, 13, 7),
                        "RightLowerArm": (-37, 1, 1), "RightHand": (0, 0, 0), "LeftUpperLeg": (-5, -1, 3), "LeftLowerLeg": (32, 0, 0), "LeftFoot": (-1, 2, -1),
                        "RightUpperLeg": (-99, 0, -9), "RightLowerLeg": (112, 0, 0), "RightFoot": (-14, 11, -15)},
              "step": {"LeftUpperLeg": (-50, 0, 0), "LeftLowerLeg": (45, 0, 0), "RightUpperLeg": (32, 0, 0), "RightLowerLeg": (25, 0, 0),
                       "LeftUpperArm": (32, 0, 0), "RightUpperArm": (-32, 0, 0)},
              "cower": {"LeftUpperLeg": (-70, 0, 0), "LeftLowerLeg": (95, 0, 0), "RightUpperLeg": (-70, 0, 0), "RightLowerLeg": (95, 0, 0), "LeftFoot": (-25, 0, 0), "RightFoot": (-25, 0, 0),
                        "LeftUpperArm": (-120, 0, -20), "RightUpperArm": (-120, 0, 20), "LeftLowerArm": (-70, 0, 0), "RightLowerArm": (-70, 0, 0), "UpperTorso": (20, 0, 0), "Head": (10, 0, 0)}},
    "arm_turn": 0,                               # his arms already rest beside his belly; the build prints how close they come
    "points": {"HatAttachment": ("Head", (0, 0.10, 5.03)), "GripAttachment": ("Hand", (1.50, 0.06, 1.62)),
               "ShoulderAttachment": ("UpperArm", (0.97, 0.150, 3.07)),
               "BodyBackAttachment": ("UpperTorso", (0, 0.90, 2.60))},      # where his back is upright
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
    elbow = float((np.array(ELBOW) - SHOULDER) @ np.array(ARM))
    found = {}

    for s in range(shell.max() + 1):
        v = np.where(shell == s)[0]
        p, lo, hi = P[v], P[v].min(0), P[v].max(0)

        def put(**weights):
            for n, w in weights.items():
                W[v, ix[n]] = w
                own[v, ix[n]] = 1

        if (lo[2] + hi[2]) / 2 > 3.30:
            kind = "head"                        # hat and all, turning in the collar
            put(Head=1)
        elif lo[2] < 0.20 and hi[2] > 0.68:
            kind = "sock"                        # stiff in the sandal, bending above the strap
            shin = ramp(p[:, 2], 0.40, 0.62)
            put(Foot=1 - shin, LowerLeg=shin)
        elif hi[2] < 0.68:
            kind = "sandal"
            put(Foot=1)
        elif hi[2] < 1.35 and lo[2] > 0.50:
            kind = "leg"
            shin = 1 - ramp(p[:, 2], 0.74, 1.10)
            put(UpperLeg=1 - shin, LowerLeg=shin)
        elif lo[0] > 0.50 and along[v].max() > 1.20:
            kind = "arm and hand"
            fore, hand = ramp(along[v], elbow - 0.17, elbow + 0.17), ramp(along[v], _len - 0.07, _len + 0.11)
            put(UpperArm=1 - fore, LowerArm=fore * (1 - hand), Hand=hand)
        elif lo[0] > 0.50:
            kind = "sleeve"
            put(UpperArm=1)
        elif hi[2] < 1.80:
            kind = "shorts"
            far = np.hypot((p[:, 0] - 0.475) / 0.45, p[:, 1] / 0.52)               # the leg is what stands under it
            leg = (1 - ramp(p[:, 2], 1.08, 1.44)) * (1 - ramp(far, 1.02, 1.40))
            put(LowerTorso=1 - leg, UpperLeg=leg)
        else:
            kind = "shirt"                       # everything on the chest bends the same way, so nothing slides apart
            low = 0.50 * np.clip((2.75 - p[:, 2]) / 1.37, 0, 1)                   # over the whole belly: a sharp waist squashes the flowers
            put(UpperTorso=1 - low, LowerTorso=low)
        found[kind] = found.get(kind, 0) + 1
    print("[rig15] pieces:", found)
    return names, W, own


def decals(out_dir):
    """One flower: five round cream petals and a yellow middle, on nothing."""
    from PIL import Image, ImageDraw
    n = 2048
    im = Image.new("RGBA", (n, n), (253, 243, 216, 0))
    d = ImageDraw.Draw(im)
    dot = lambda x, y, r, c: d.ellipse([(0.5 + (x - r) / 2) * n, (0.5 - (y + r) / 2) * n, (0.5 + (x + r) / 2) * n, (0.5 - (y - r) / 2) * n], fill=c)
    for k in range(5):
        a = math.radians(90 + 72 * k)
        dot(0.585 * math.cos(a), 0.585 * math.sin(a), 0.400, (253, 243, 216, 255))
    dot(0, 0, 0.42, (253, 243, 216, 255))
    dot(0, 0, 0.405, (253, 201, 32, 255))
    im.resize((512, 512), Image.LANCZOS).save(os.path.join(out_dir, "flower.png"))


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

    def sheet(name, rows, mat, away=(0, 0, 0)):
        """An open cloth: rows of points, all the same length, facing away from a point."""
        bm = bmesh.new()
        vs = [[bm.verts.new(p) for p in row] for row in rows]
        for a, b in zip(vs, vs[1:]):
            for j in range(len(a) - 1):
                bm.faces.new((a[j], a[j + 1], b[j + 1], b[j])).material_index = mat
        bm.normal_update()
        if sum(f.normal.dot(f.calc_center_median() - Vector(away)) * f.calc_area() for f in bm.faces) < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        obj = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(obj)
        return obj

    def on(field, x, z, lo=-1.6, hi=0.4):
        """Where a shape is, straight behind a point of the front view."""
        ys = np.linspace(lo, hi, 2401)
        inside = field(np.stack([np.full(2401, x), ys, np.full(2401, z)], 1)) < 0
        return np.array([x, ys[np.argmax(inside)], z])

    # ------------------------------------------------------------ head and ears

    SKULL = [(3.060, 0.230, -0.440, 0.300), (3.090, 0.300, -0.500, 0.330), (3.140, 0.395, -0.590, 0.370), (3.200, 0.480, -0.680, 0.420), (3.270, 0.552, -0.745, 0.475),
             (3.330, 0.597, -0.778, 0.520), (3.400, 0.640, -0.790, 0.575), (3.500, 0.676, -0.805, 0.650), (3.600, 0.690, -0.828, 0.700), (3.660, 0.691, -0.838, 0.720),
             (3.720, 0.688, -0.824, 0.730), (3.800, 0.675, -0.772, 0.735), (3.900, 0.645, -0.692, 0.720), (4.000, 0.615, -0.638, 0.670), (4.100, 0.595, -0.604, 0.590),
             (4.200, 0.575, -0.576, 0.490), (4.300, 0.550, -0.546, 0.400), (4.400, 0.520, -0.500, 0.340), (4.500, 0.480, -0.435, 0.300), (4.650, 0.390, -0.310, 0.250)]
    skull_ = stack([(z, 0, w, f, b) for z, w, f, b in SKULL], p=2.1, egg=0.05)
    neck = sm.Cone((0, 0.06, 2.95), (0, 0.06, 3.35), 0.34, 0.40)
    skull = lambda P: smin(skull_(P), neck(P), 0.03)
    # the eyes are shallow lenses sunk into the face; e_x, e_f, e_u: across, forward and up
    out = math.radians(30)
    face_f = Field(skull, *nowhere)              # the face without the sockets, to lay things on
    e_x, e_f, e_u = Vector((math.cos(out), math.sin(out), 0)), Vector((math.sin(out), -math.cos(out), 0)), Vector((0, 0, 1))
    eye_at = Vector(on(face_f, 0.232, 4.082))
    eye_r, eye_c = (0.170, 0.090, 0.187), eye_at - e_f * 0.050
    dent = sm.Ellipsoid(eye_at + e_f * 0.110, (0.210, 0.128, 0.225), side=e_x)
    skull_f = Field(lambda P: smax(skull(P), -dent(P), 0.080), (-0.78, -0.94, 2.90), (0.78, 0.82, 4.76))
    head = quads("Head", skull_f, 1150, SKIN, h=0.026)

    # the open mouth is cut out of the face: lip line above, a deep bowl below
    lip = lambda x: 3.612 + 0.100 * (np.asarray(x) / 0.355) ** 2
    jaw = lambda x: 3.706 - 0.344 * np.clip(1 - np.abs(np.asarray(x) / 0.360) ** 2.25, 0, 1) ** (1 / 2.0)
    rim = [(x, float(lip(x))) for x in 0.346 * np.sin(np.linspace(-1.35, 1.35, 17)) / math.sin(1.35)]
    rim += [(x, float(jaw(x))) for x in 0.360 * np.sin(np.linspace(math.pi / 2, -math.pi / 2, 29))]
    mid = (0.0, 3.560)
    rings = [[Vector((x, -1.30, z)) for x, z in rim]]
    for k, deep in ((1.0, 0.040), (0.95, 0.082), (0.75, 0.125), (0.40, 0.145)):
        ring = [(mid[0] + (x - mid[0]) * k, mid[1] + (z - mid[1]) * k) for x, z in rim]
        rings.append([Vector(on(face_f, x, z)) + Vector((0, deep, 0)) for x, z in ring])
    cutter = ds.loft("MouthCutter", rings, [MOUTH] * 4, end=Vector(on(face_f, *mid)) + Vector((0, 0.150, 0)))
    cut = head.modifiers.new("Mouth", "BOOLEAN")
    cut.operation, cut.solver, cut.object = "DIFFERENCE", "EXACT", cutter
    ds.activate(head)
    bpy.ops.object.modifier_apply(modifier=cut.name)
    bpy.data.objects.remove(cutter)
    bm = bmesh.new()
    bm.from_mesh(head.data)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-4)
    bm.normal_update()
    mids, ways = np.array([f.calc_center_median()[:] for f in bm.faces]), np.array([f.normal[:] for f in bm.faces])
    out_ = np.stack([face_f(mids + e) - face_f(mids - e) for e in np.eye(3) * 2e-3], 1)
    walls = (ways * out_).sum(1) < 0.6 * np.linalg.norm(out_, axis=1)                       # the sides of the cut do not face the way his skin does
    inside = ((face_f(mids) < -0.012) | walls) & (mids[:, 1] < -0.4) & (mids[:, 2] > 3.33) & (mids[:, 2] < 3.74) & (np.abs(mids[:, 0]) < 0.37)
    for f, deep in zip(bm.faces, inside):
        f.material_index = MOUTH if deep else SKIN
    print(f"[make] mouth: {int(inside.sum())} faces cut into the head")
    bm.to_mesh(head.data)
    bm.free()

    # upper teeth: one smooth arch just behind the lip
    bite = pchip([0, 0.10, 0.18, 0.24, 0.275, 0.292], [3.524, 3.534, 3.558, 3.596, 3.640, 3.676])
    rows = []
    for x in 0.292 * np.sin(np.linspace(-math.pi / 2, math.pi / 2, 21)):
        top, low, row = float(lip(x)), float(bite(abs(x))), []
        for z, deep in ((top + 0.030, 0.045), (top + 0.004, 0.026), (top - (top - low) * 0.30, 0.017), (top - (top - low) * 0.65, 0.016), (low + 0.012 * min(1, (top - low) / 0.05), 0.022),
                        (low, 0.036), (low + 0.004, 0.090)):
            row.append(Vector(on(face_f, x, z)) + Vector((0, deep + 0.030 * (abs(x) / 0.292) ** 4, 0)))
        rows.append(row)
    parts.append(sheet("Teeth", rows, TEETH, away=(0, 0, 3.6)))
    ball = sm.Ellipsoid(on(face_f, 0, 3.40) + np.array((0, 0.112, -0.040)), (0.205, 0.100, 0.112), axis=(0, 0.35, 1))
    tongue = lambda P: smax(ball(P), face_f(P) + 0.026, 0.030)
    parts.append(quads("Tongue", Field(tongue, (-0.24, -0.86, 3.20), (0.24, -0.50, 3.52)), 150, TONGUE, h=0.014, tries=2))

    ear_c, ear_n = np.array((0.680, 0.205, 3.815)), np.array((0.72, -0.69, 0.03))
    ear = sm.Ellipsoid(ear_c, (0.096, 0.188, 0.214), axis=(0.02, 0.05, 1), side=ear_n)
    dish = sm.Ellipsoid(ear_c + ear_n * 0.142 + np.array((0.0, 0.0, 0.010)), (0.104, 0.118, 0.136), axis=(0.02, 0.05, 1), side=ear_n)
    ear_f = Field(lambda P: smax(ear(P), -dish(P), 0.045), (0.46, 0.00, 3.56), (0.90, 0.44, 4.08), sym=False)
    both(cull(quads("Ear", ear_f, 260, SKIN, h=0.015, tries=2), (skull_f, 0.03)))

    # ------------------------------------------------------------ hair: the sides and back, down to the nape

    mass = stack([(z, 0, w + 0.042, f - 0.036, b + 0.044) for z, w, f, b in SKULL if z > 3.10], p=2.1, egg=0.05, k=0.02)
    # where he has no hair, in studs round the head and up: his face, down the sideburn, round the ear, and the neck below
    def round_(x, y, z):
        return 0.66 * math.atan2(y, max(x, 0.0))

    wide, fore, aft = (pchip([r[0] for r in SKULL], [r[i] for r in SKULL]) for i in (1, 2, 3))

    def beside(y, z):
        """A point of the side view (y, z) on the head."""
        c, h = float(fore(z) + aft(z)) / 2, float(aft(z) - fore(z)) / 2
        return round_(float(wide(z)) * (1 - min(abs((y - c) / h), 1) ** 2.1) ** (1 / 2.1), y, z), z

    def behind(x, z):
        """A point of the back view (x, z) on the head."""
        c, h = float(fore(z) + aft(z)) / 2, float(aft(z) - fore(z)) / 2
        return round_(x, c + h * (1 - min(x / float(wide(z)), 1) ** 2.1) ** (1 / 2.1), z), z

    BARE = [(-2.0, 2.8), (2.0, 2.8), (2.0, 3.420)] + [behind(*q) for q in ((0.0, 3.420), (0.150, 3.425), (0.290, 3.446), (0.400, 3.486), (0.490, 3.545), (0.555, 3.620), (0.590, 3.690))]
    BARE += [beside(*q) for q in ((0.335, 3.780), (0.335, 3.880), (0.310, 3.970), (0.250, 4.030), (0.170, 4.050), (0.105, 4.030), (0.066, 3.985), (0.034, 3.936), (-0.020, 3.900),
                                  (-0.074, 3.906), (-0.112, 3.948), (-0.126, 4.015), (-0.130, 4.095), (-0.182, 4.172), (-0.222, 4.260), (-0.212, 4.360), (-0.150, 4.450))]
    BARE = np.array(BARE + [(BARE[-1][0] + 0.10, 4.560), (BARE[-1][0] + 0.10, 6.0), (-2.0, 6.0)])

    def bare(P):
        """Distance into the bare area: positive on his face, negative where hair may grow."""
        q = np.stack([0.66 * np.arctan2(P[:, 1], np.maximum(P[:, 0], 0.0)), P[:, 2]], 1)
        best, within = np.full(len(q), 1e9), np.zeros(len(q), bool)
        for a, b in zip(BARE, np.roll(BARE, -1, 0)):
            e, w = b - a, q - a
            t = np.clip(w @ e / (e @ e), 0, 1)
            best = np.minimum(best, ((w - t[:, None] * e) ** 2).sum(1))
            up, down = (a[1] <= q[:, 1]) & (b[1] > q[:, 1]), (b[1] <= q[:, 1]) & (a[1] > q[:, 1])
            left = e[0] * w[:, 1] - e[1] * w[:, 0]
            within ^= (up & (left > 0)) | (down & (left < 0))
        return np.where(within, 1, -1) * np.sqrt(best)

    hair_f = Field(lambda P: smax(mass(P), bare(P), 0.030), (-0.80, -0.40, 3.28), (0.80, 0.86, 4.74))
    hair = quads("Hair", hair_f, 1300, HAIR, h=0.021)

    # ------------------------------------------------------------ face

    nose_f = Field(sm.Ellipsoid((0, -0.840, 3.874), (0.192, 0.178, 0.168), axis=(0, 0.10, 1)), (-0.24, -1.08, 3.65), (0.24, -0.60, 4.10))
    parts.append(cull(quads("Nose", nose_f, 270, NOSE, h=0.018, tries=2), (skull_f, 0.02)))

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
                         lift * rim_) for i in range(segs)] for k, rim_ in ((1.02, -1.0), (0.96, 1.0), (0.55, 1.0))]
        return ds.loft(name, rings, [mat] * 2, start=None, end=on_eye(cx, cz, lift))

    both(dot("Iris", 0.180, 4.078, 0.086, 0.100, 0.006, IRIS, 24))
    both(dot("Pupil", 0.180, 4.072, 0.050, 0.056, 0.010, PUPIL, 16))
    parts.append(dot("Glint", 0.198, 4.128, 0.020, 0.020, 0.014, WHITE, 10))           # the same side on both, as light is
    twin = dot("Glint", 0.158, 4.128, 0.020, 0.020, 0.014, WHITE, 10)
    parts.append(mirrored(twin))
    bpy.data.objects.remove(twin)

    line = [on(face_f, x, z) for x, z in ((0.146, 4.398), (0.212, 4.404), (0.288, 4.366), (0.342, 4.312))]
    both(tube("Brow", [tuple(p) for p in line], [0.055, 0.060, 0.053, 0.031], (0, 1, 0.2), 12, mat=BROW, flat=0.62))

    # ------------------------------------------------------------ the straw hat, tipped back

    tip = math.radians(22.8)
    hat_c, h_x, h_f, h_a = Vector((0, 0.115, 4.262)), Vector((1, 0, 0)), Vector((0, -math.cos(tip), math.sin(tip))), Vector((0, math.sin(tip), math.cos(tip)))
    hoop = lambda r, h, back=0.0: ds.ellipse_ring(hat_c + h_a * h - h_f * back, h_x, h_f, r, r, 42)
    brim = [(0.470, 0.066), (0.620, 0.046), (0.760, 0.036), (0.900, 0.010), (1.000, -0.024), (1.060, -0.046), (1.096, -0.040), (1.114, -0.008), (1.104, 0.030), (1.060, 0.066),
            (0.950, 0.110), (0.800, 0.146), (0.680, 0.168), (0.612, 0.180)]
    ribbon = [(0.618, 0.188), (0.619, 0.206), (0.613, 0.290), (0.602, 0.372), (0.594, 0.382), (0.578, 0.380)]
    crown = [(0.574 * math.sqrt(1 - ((h - 0.38) / 0.397) ** 2.4), h) for h in (0.425, 0.485, 0.545, 0.602, 0.652, 0.695, 0.730, 0.755, 0.770)]
    rows = [hoop(r, h, 0.035 * min(1, max(0, (0.93 - r) / 0.30)) if i > 9 else 0) for i, (r, h) in enumerate(brim)] + [hoop(r, h, 0.035) for r, h in ribbon + crown]
    mats = [HAT] * len(brim) + [BAND] * (len(ribbon) - 1) + [HAT] * len(crown)
    parts.append(ds.loft("Hat", rows, mats, start=None, end=hat_c + h_a * 0.777 - h_f * 0.035))

    # ------------------------------------------------------------ the shirt: a round body, open at the hem

    body, slope = stack(BODY, p=2.15), sm.Cone((0.44, 0.11, 3.040), (0.79, 0.15, 2.905), 0.206, 0.246, flat=1.20)
    shirt_f = Field(lambda P: smin(body(P), slope(P), 0.10), (-1.16, -1.32, 1.30), (1.16, 1.08, 3.40))
    shirt = quads("Shirt", shirt_f, 1500, SHIRT, h=0.036)

    def open_hem(obj, at, normal, centre, rings_, faces_of=lambda f: True):
        """Cuts a piece off below a plane and folds the edge in, so nobody looks through it."""
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        faces = [f for f in bm.faces if faces_of(f.calc_center_median())]
        geom = list({v for f in faces for v in f.verts}) + list({e for f in faces for e in f.edges}) + faces
        bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-4, plane_co=at, plane_no=normal, clear_inner=True)
        rim_ = [e for e in bm.edges if e.is_boundary and all(faces_of(v.co) for v in e.verts)]
        mat = bm.faces[:][0].material_index
        for k, up in rings_:
            new = bmesh.ops.extrude_edge_only(bm, edges=rim_)["geom"]
            for v in new:
                if isinstance(v, bmesh.types.BMVert):
                    c = Vector((centre[0], centre[1], v.co.z))
                    v.co = c + (v.co - c) * k + Vector((0, 0, up))
            rim_ = [e for e in new if isinstance(e, bmesh.types.BMEdge)]
        for f in bm.faces:
            f.material_index = mat
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.to_mesh(obj.data)
        bm.free()

    open_hem(shirt, (0, -1.20, 1.430), (0, -0.040, 1.0), (0, -0.115), ((0.990, -0.014), (0.955, -0.004), (0.840, 0.090)))
    co = sm._get_co(shirt)
    co[:, 2] += 0.065 * np.clip(np.abs(co[:, 0]) / 1.03, 0, 1) ** 2 * np.clip((1.80 - co[:, 2]) / 0.36, 0, 1) ** 1.5
    sm._set_co(shirt, co)

    def cloth(x, z, lift):
        """A point on the front of the shirt, lifted off it."""
        q = on(shirt_f, x, z)
        e = np.eye(3) * 2e-3
        n = Vector(shirt_f(q + e) - shirt_f(q - e)).normalized()
        return Vector(q) + n * lift

    # his chest in the open collar, then lapels and collar around it
    vee = lambda z: 0.235 * (z - 2.830) / 0.230
    rows = [[cloth(t * (max(vee(z), 0.0) + min(0.032, (z - 2.826) * 1.2)), z, 0.005) for t in (-1, -0.66, -0.33, 0, 0.33, 0.66, 1)] for z in (2.830, 2.860, 2.900, 2.950, 3.000, 3.050, 3.100, 3.150, 3.190, 3.220)]
    parts.append(sheet("Chest", rows, SKIN, away=(0, 0, 2.7)))
    lapel = [((0.002, 2.828), (0.012, 2.822)), ((0.035, 2.864), (0.125, 2.858)), ((0.082, 2.910), (0.245, 2.890)), ((0.130, 2.957), (0.322, 2.926)), ((0.178, 3.004), (0.352, 2.972)),
             ((0.212, 3.038), (0.340, 3.012)), ((0.236, 3.060), (0.312, 3.036))]
    rows = []
    for (xi, zi), (xo, zo) in lapel:
        wide = math.hypot(xo - xi, zo - zi)
        k, at = min(1.0, wide / 0.10), lambda t, lift: cloth(xi + (xo - xi) * t, zi + (zo - zi) * t, lift)
        rows.append([at(0.10, -0.020), at(0.0, 0.004), at(0.08, 0.004 + 0.022 * k), at(0.5, 0.004 + 0.027 * k), at(0.92, 0.004 + 0.022 * k), at(1.0, 0.010 * k), at(0.94, -0.022)])
    both(ds.loft("Lapel", rows, [SHIRT] * (len(rows) - 1)))

    tops = [cloth(0.236, 3.060, 0.026), cloth(0.292, 3.105, 0.040)]
    tops += [Vector(q) for q in ((0.380, -0.300, 3.172), (0.465, -0.150, 3.234), (0.518, 0.020, 3.290), (0.528, 0.190, 3.328), (0.490, 0.350, 3.344), (0.380, 0.470, 3.354),
                                 (0.200, 0.545, 3.358), (0.0, 0.565, 3.360))]
    lows = [(0.316, -0.560, 3.036), (0.440, -0.500, 2.984), (0.550, -0.430, 2.954), (0.604, -0.330, 2.990), (0.626, -0.180, 3.062), (0.646, 0.040, 3.142), (0.650, 0.250, 3.192),
            (0.570, 0.480, 3.200), (0.320, 0.640, 3.180), (0.0, 0.690, 3.168)]
    lows = [Vector(q) for q in shirt_f.project(lows, 6)]
    lows[-1].x = 0.0
    flap = []
    for t, b in zip(ds.spline(tops, 3), ds.spline(lows, 3)):
        outward = Vector((t.x + b.x, t.y + b.y - 0.16, 0.55)).normalized()
        m = (t + b) / 2 + outward * 0.030
        flap.append([t - outward * 0.050, t + outward * 0.004, m + outward * 0.012, b + outward * 0.034, b + outward * 0.012 - Vector((0, 0, 0.010)), b - outward * 0.035])
    both(ds.loft("Collar", flap, [SHIRT] * (len(flap) - 1), end=None))

    # ------------------------------------------------------------ short sleeves, bare arms and hands

    s0, u_v, a_v = np.array(SHOULDER), np.array(UPPER), np.array(ARM)
    across = np.cross((0, 1, 0), u_v)
    across = across / np.linalg.norm(across)

    def cuff(d, r, ry, segs=28):
        return ds.ellipse_ring(s0 + u_v * d, -across, (0, 1, 0), r, ry, segs)

    ends = [(0.010 - 0.200 * math.sin(a), 0.262 * math.cos(a)) for a in map(math.radians, (74, 52, 28, 0))]
    tube_ = [(d, r, r * 1.22) for d, r in ends] + [(0.110, 0.262, 0.322), (0.220, 0.257, 0.324), (0.330, 0.249, 0.325), (0.430, 0.245, 0.327), (0.500, 0.243, 0.328)]
    hem_ = [(0.530, 0.240, 0.325), (0.544, 0.231, 0.316), (0.542, 0.218, 0.303), (0.480, 0.205, 0.288)]
    both(ds.loft("Sleeve", [cuff(*r) for r in tube_ + hem_], [SLEEVE] * (len(tube_) + 3), start=tuple(s0 - u_v * 0.190), end=None))

    e0, w0 = np.array(ELBOW), np.array(WRIST)
    limb = [(sm.Cone(s0 + u_v * 0.40, e0, 0.204, 0.216, flat=1.33), 0.0), (sm.Cone(e0, w0 + np.array((0.012, 0, 0)), 0.216, 0.250, flat=1.22), 0.08),
            (sm.Ellipsoid((1.558, 0.170, 1.830), (0.300, 0.365, 0.320), axis=(-0.35, 0, 1)), 0.10)]
    fingers = [((1.612, -0.090, 1.740), (1.506, -0.108, 1.466), 0.136, 0.124), ((1.700, 0.170, 1.740), (1.626, 0.172, 1.460), 0.139, 0.127),
               ((1.738, 0.428, 1.755), (1.704, 0.434, 1.508), 0.130, 0.119)]
    fingers = [sm.Cone(*f) for f in fingers]
    thumb = [sm.Cone((1.370, -0.010, 1.960), (1.262, -0.170, 1.790), 0.140, 0.118), sm.Cone((1.262, -0.170, 1.790), (1.258, -0.225, 1.660), 0.118, 0.112)]

    def hand_fn(P):
        d = None
        for shape, k in limb:
            d = shape(P) if d is None else smin(d, shape(P), max(k, 1e-3))
        f = np.full(len(P), 10.0)
        for finger in fingers:
            f = smin(f, finger(P), 0.004)
        return smin(smin(d, f, 0.035), smin(thumb[0](P), thumb[1](P), 0.03), 0.045)

    hand = quads("Hand", Field(hand_fn, (0.80, -0.44, 1.28), (2.00, 0.64, 2.90), sym=False), 1200, SKIN, h=0.018, tries=5)
    cull(hand, (Field(lambda P: (P - s0) @ u_v - 0.440, *nowhere, sym=False), 0.0))
    both(hand)

    # ------------------------------------------------------------ shorts, legs, socks and sandals

    hips = stack([(1.150, 0, 0.520, -0.440, 0.420), (1.200, 0, 0.700, -0.620, 0.560), (1.290, 0, 0.850, -0.810, 0.690), (1.400, 0, 0.925, -0.960, 0.790),
                  (1.500, 0, 0.965, -1.050, 0.860), (1.600, 0, 0.985, -1.090, 0.890), (1.720, 0, 0.985, -1.090, 0.890)], p=2.15, k=0.05)
    leg = stack([(0.860, 0.475, 0.424, -0.470, 0.478), (1.000, 0.475, 0.428, -0.478, 0.484), (1.120, 0.472, 0.430, -0.480, 0.486), (1.260, 0.468, 0.432, -0.470, 0.480),
                 (1.450, 0.460, 0.430, -0.440, 0.450)], p=2.35)
    shorts_f = Field(lambda P: smin(hips(P), leg(P), 0.050), (-1.06, -1.16, 0.80), (1.06, 0.96, 1.80))
    shorts = quads("Shorts", shorts_f, 760, SHORTS, h=0.030)
    for sx in (1, -1):
        open_hem(shorts, (0.475 * sx, 0, 0.914), (-0.060 * sx, 0, 1.0), (0.475 * sx, 0.004), ((0.980, -0.012), (0.900, -0.004), (0.740, 0.060)),
                 lambda c, sx=sx: c.x * sx > 0 and c.z < 1.12)
    calf = [(1.220, 0.318), (1.100, 0.318), (1.010, 0.316), (0.930, 0.313), (0.850, 0.309), (0.770, 0.303), (0.690, 0.298)]
    both(ds.loft("Leg", [ds.ellipse_ring((0.460, 0.030, z), (1, 0, 0), (0, 1, 0), r, r * 1.03, 24) for z, r in calf], [SKIN] * (len(calf) - 1), start=None, end=None))

    turn = math.radians(30)
    toe, side = np.array((math.sin(turn), -math.cos(turn), 0)), np.array((math.cos(turn), math.sin(turn), 0))
    centre = np.array((0.567, -0.140, 0.0))
    ankle = stack([(0.120, 0.448, 0.300, -0.250, 0.372), (0.300, 0.452, 0.302, -0.262, 0.386), (0.420, 0.456, 0.296, -0.268, 0.366), (0.540, 0.460, 0.300, -0.276, 0.342),
                   (0.640, 0.460, 0.308, -0.284, 0.344), (0.700, 0.460, 0.306, -0.282, 0.342)], p=2.0, k=0.018)

    def foot_fn(P):
        q = P - centre
        l, w, z = q @ toe / 0.565, q @ side / 0.322, P[:, 2] - 0.120
        top = np.interp(l, [-1, -0.5, 0, 0.35, 0.60, 1], [0.300, 0.350, 0.390, 0.355, 0.300, 0.265])
        up_, down = np.maximum(z, 0) / top, np.maximum(-z, 0) / 0.10
        r = np.maximum((np.abs(l) ** 3.2 + np.abs(w) ** 2.4 + up_ ** 2.05 + down ** 2.4) ** (1 / 2.3), 1e-3)
        rad = np.maximum(np.linalg.norm(np.stack([l * 0.565, w * 0.322, z]), axis=0), 1e-3)
        return rad * (1 - 1 / r)

    sock_f = Field(lambda P: smin(foot_fn(P), ankle(P), 0.070), (0.04, -0.78, 0.00), (1.08, 0.48, 0.80), sym=False)
    sock = quads("Sock", sock_f, 600, SOCK, h=0.020)
    ribs = [(0.636, 0.292), (0.648, 0.322), (0.668, 0.328), (0.730, 0.329), (0.749, 0.318), (0.746, 0.300), (0.730, 0.290)]
    both(ds.loft("Cuff", [ds.ellipse_ring((0.460, 0.030, z), (1, 0, 0), (0, 1, 0), r, r * 1.025, 26) for z, r in ribs], [SOCK] * (len(ribs) - 1), start=None, end=None))

    def sole_ring(k, z, segs=36):
        ring = []
        for i in range(segs):
            ca, sa, lo, hi = abs(math.cos(2 * math.pi * i / segs)), abs(math.sin(2 * math.pi * i / segs)), 0.5, 2.0
            for _ in range(30):                  # how far out the edge is this way
                mid_ = (lo + hi) / 2
                lo, hi = (mid_, hi) if (mid_ * ca) ** 2.7 + (mid_ * sa) ** 2.5 < 1 else (lo, mid_)
            ring.append(Vector(centre + toe * (lo * k * math.cos(2 * math.pi * i / segs) * 0.625) + side * (lo * k * math.sin(2 * math.pi * i / segs) * 0.378) + np.array((0, 0, z))))
        return ring

    both(ds.loft("Sole", [sole_ring(*r) for r in ((0.955, 0.0), (0.988, 0.012), (1.0, 0.040), (1.0, 0.120), (0.988, 0.148), (0.955, 0.158), (0.800, 0.156))], [SANDAL] * 6))

    def strap(name, lines, half, lift):
        """A band over the foot; lines: where its middle lies along the foot at his big toe's side, on top and outside."""
        rows, base = [], centre + np.array((0, 0, 0.130))
        for phi in np.linspace(math.radians(-8), math.radians(188), 25):         # from the outside over the top to the inside
            c, s_ = math.cos(phi), math.sin(phi)
            up_ = max(s_, 0.0)
            l = (lines[2] if c > 0 else lines[0]) * (1 - up_ ** 1.3) + lines[1] * up_ ** 1.3
            way = side * c + np.array((0, 0, s_)) + toe * 0.45 * up_           # leaning forward, so it comes out in front of the leg
            way = way / np.linalg.norm(way)
            ring = []
            for off, rise in ((-half, -0.030), (-half, lift * 0.55), (-half + 0.022, lift), (0, lift + 0.005), (half - 0.022, lift), (half, lift * 0.55), (half, -0.030)):
                t = np.linspace(0.05, 0.62, 600)
                q = base + toe * (l + off - 0.140 * up_) + way * t[:, None]
                outside = sock_f(q) > 0
                far = t[np.argmax(outside)] if outside.any() else 0.05
                ring.append(Vector(base + toe * (l + off - 0.140 * up_) + way * (far + rise)))
            rows.append(ring)
        return ds.loft(name, rows, [SANDAL] * (len(rows) - 1))

    both(strap("StrapFront", (0.095, 0.300, 0.160), 0.094, 0.054))
    both(strap("StrapBack", (-0.070, 0.180, -0.010), 0.098, 0.038))

    # ------------------------------------------------------------ hide what is buried, then one mesh

    def hat_fn(P):
        """Inside the hat: positive outside."""
        q = P - np.array(hat_c)
        h, r = q @ np.array(h_a), np.hypot(q[:, 0], q @ np.array(h_f) + 0.02)
        return np.maximum(np.maximum(r - 0.60, 0.075 - h), -10)

    hat_f = Field(hat_fn, *nowhere)
    cull(head, (hair_f, 0.05), (hat_f, 0.03), (shirt_f, 0.24))      # his neck stays: the walk lifts his chin 21 degrees out of the collar
    cull(hair, (skull_f, 0.05), (hat_f, 0.03))
    for o in parts:
        if o.name.startswith("Ear"):
            cull(o, (hair_f, 0.03))
        elif o.name.startswith("Brow"):
            cull(o, (face_f, 0.012))
    cull(shirt, (skull_f, 0.24))                 # whole under the sleeves and round the neck: a lifted arm or chin shows it
    cull(shorts, (shirt_f, 0.16))
    cull(sock, (Field(lambda P: P[:, 2] - 0.135, *nowhere, sym=False), 0.0))
    parts.extend((head, hair, shirt, shorts))
    both(sock)

    # how close the arms hang to him: the arm turned about the shoulder
    arm_co = np.concatenate([sm._get_co(o) for o in parts if o.name == "Hand"])
    arm_co = arm_co[(arm_co - s0) @ a_v > 0.62]
    for t in (0, 2, 4, 6):
        a = math.radians(t)
        q = arm_co - s0
        q = np.stack([q[:, 0] * math.cos(a) + q[:, 2] * math.sin(a), q[:, 1], -q[:, 0] * math.sin(a) + q[:, 2] * math.cos(a)], 1) + s0
        print(f"[make] arms {t} degrees lower: {min(shirt_f(q).min(), shorts_f(q).min()):.3f} studs clear")

    for o in parts:
        print(f"[make] {o.name}: {ds.tris(o)} triangles")
    lie = {-1: [on(shirt_f, f[0], f[1])[1] for f in FRONT], 1: [-on(Field(lambda P: shirt_f(P * [1, -1, 1]), *nowhere, sym=False), f[0], f[1])[1] for f in BACK]}
    mats = materials(ds, out_dir, lie)
    for o in parts:                              # joining keeps each face's slot only if every part has the slots
        ds.set_materials(o, mats)
    him = ds.join(parts, "Tourist")
    ds.smooth(him, 50)

    def detail(face_):
        """Texture space by what players look at: the face most, the soles least."""
        c_, m = face_.center, face_.material_index
        if m == SKIN and c_.z > 3.05 and c_.y < 0.1:
            return 1.4
        if m in (WHITE, IRIS, PUPIL, MOUTH, TEETH, TONGUE, NOSE, BROW):
            return 1.4
        if m == SKIN and abs(c_.x) > 1.0 and c_.z < 2.2:                        # a hand in three patches, so none can fold over itself
            if abs(c_.x) < 1.37 and c_.y < 0.02:
                return 0.92                      # the thumb
            return 0.93 if face_.normal.x * math.copysign(0.90, c_.x) + face_.normal.z * 0.43 > 0 else 0.9
        if c_.z < 0.03 and face_.normal.z < -0.8:
            return 0.25
        if m in (SHIRT, SLEEVE):
            return 1.15
        return {HAT: 0.6, SHORTS: 0.7, SOCK: 0.7, SANDAL: 0.75}.get(m, 0.8)

    ds.unwrap_weighted(him, detail, size=TEX_SIZE)
    return him


def materials(ds, out_dir, lie):
    """Flat colours with a soft painted shadow where shapes meet, in slot order. lie: how far forward each flower is."""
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

    def oval(g, spots):
        """How far from a point, as a share of three radii: 1 on the edge."""
        total = 0.0
        for v, c, r in spots:
            d = g.maprange(v, c - r, c + r, -1.0, 1.0, clamp=False)
            total = g.math("ADD", total, g.math("MULTIPLY", d, d))
        return total

    skin = ds.Graph("Skin")
    side = skin.math("ABSOLUTE", skin.x)
    tone = skin.mix("#fdbf8a", "#f8b078", skin.maprange(oval(skin, ((side, 0.735, 0.105), (skin.y, 0.150, 0.105), (skin.z, 3.825, 0.135))), 1.10, 0.30))       # the hollow of the ear
    front = skin.maprange(skin.y, -0.30, -0.42)
    blush = skin.math("MULTIPLY", skin.maprange(oval(skin, ((side, 0.462, 0.150), (skin.z, 3.800, 0.125))), 1.15, 0.25), front)
    ring = oval(skin, ((side, 0.232, 0.146), (skin.z, 4.084, 0.184)))                         # a darker rim round his eyes, most of it above
    rim = skin.math("MULTIPLY", skin.math("MULTIPLY", skin.maprange(ring, 1.24, 1.06), front), skin.maprange(skin.z, 4.08, 4.20, 0.0, 0.70))
    tone = skin.mix(tone, "#b8683a", rim)
    # little painted shadow on neck, arms and thighs: hems and collar slide over them when he moves
    slides = skin.math("MULTIPLY", skin.maprange(skin.z, 0.72, 0.82), skin.maprange(skin.z, 3.34, 3.24))
    slides = skin.math("MULTIPLY", slides, skin.math("SUBTRACT", 1.0, skin.math("MULTIPLY", skin.maprange(side, 1.00, 1.10), skin.maprange(skin.z, 2.10, 2.00))))
    shaded(skin, skin.mix(tone, "#fd9670", skin.math("MULTIPLY", blush, 0.75)), 0.85, "#ee9f6c", 0.10, keep=skin.math("SUBTRACT", 1.0, skin.math("MULTIPLY", slides, 0.75)))

    nose = ds.Graph("Nose")
    shaded(nose, nose.mix("#ee6440", "#fd8159", nose.maprange(nose.z, 3.72, 3.90)), 0.75, "#e08a70", 0.08)

    hair = ds.Graph("Hair")
    shaded(hair, hair.mix("#4a260f", "#5c3115", hair.maprange(hair.z, 3.40, 4.00)), 0.80, "#8a6a5e", 0.16)

    def flower(g, base, u, v, ru, rv, turn, mask):
        """Lays the painted flower on: u and v are studs from its middle."""
        a, b = g.math("DIVIDE", u, 2 * ru), g.math("DIVIDE", v, 2 * rv)
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        col, alpha = g.decal(os.path.join(out_dir, "flower.png"), g.math("ADD", g.math("ADD", g.math("MULTIPLY", a, c), g.math("MULTIPLY", b, s)), 0.5),
                             g.math("ADD", g.math("SUBTRACT", g.math("MULTIPLY", b, c), g.math("MULTIPLY", a, s)), 0.5))
        return g.mix(base, col, g.math("MULTIPLY", alpha, mask))

    def dot(g, q, axis):
        return g.math("ADD", g.math("ADD", g.math("MULTIPLY", q[0], axis[0]), g.math("MULTIPLY", q[1], axis[1])), g.math("MULTIPLY", q[2], axis[2]))

    teal = "#0abdb1"
    shirt = ds.Graph("Shirt")
    side = shirt.math("ABSOLUTE", shirt.x)
    ahead, behind = shirt.maprange(shirt.y, -0.20, -0.22), shirt.maprange(shirt.y, 0.20, 0.22)
    low = shirt.maprange(shirt.z, 3.10, 3.08)
    seam = shirt.math("MULTIPLY", shirt.math("MULTIPLY", shirt.maprange(side, 0.010, 0.004), ahead), shirt.maprange(shirt.z, 2.84, 2.82))
    cloth = shirt.mix(teal, "#07867f", shirt.math("MULTIPLY", seam, 0.50))
    for way, where, spots in ((-1, ahead, FRONT), (1, behind, BACK)):
        for (cx, cz, ru, rv, turn, yaw, pitch), cy in zip(spots, lie[way]):
            yaw, pitch = math.radians(yaw), math.radians(pitch)
            q = shirt.math("SUBTRACT", side, cx), shirt.math("SUBTRACT", shirt.y, cy), shirt.math("SUBTRACT", shirt.z, cz)
            u = dot(shirt, q, (math.cos(yaw), -way * math.sin(yaw), 0.0))
            v = dot(shirt, q, (-math.sin(yaw) * math.sin(pitch), -way * math.cos(yaw) * math.sin(pitch), math.cos(pitch)))
            cloth = flower(shirt, cloth, u, v, ru, rv, turn, shirt.math("MULTIPLY", where, low))
    # hardly any shadow between arm and shirt: it would stay behind as a smudge when he lifts the arm
    beside = shirt.math("MULTIPLY", shirt.maprange(side, 0.62, 0.74), shirt.maprange(shirt.z, 3.12, 3.04))
    shaded(shirt, cloth, 0.85, "#6fa9a6", 0.12, keep=shirt.math("SUBTRACT", 1.0, beside))

    sleeve = ds.Graph("Sleeve")
    side = sleeve.math("ABSOLUTE", sleeve.x)
    dx, dz = sleeve.math("SUBTRACT", side, SHOULDER[0]), sleeve.math("SUBTRACT", sleeve.z, SHOULDER[2])
    down = sleeve.math("ADD", sleeve.math("MULTIPLY", dx, UPPER[0]), sleeve.math("MULTIPLY", dz, UPPER[2]))
    outer = sleeve.math("ADD", sleeve.math("MULTIPLY", dx, -UPPER[2]), sleeve.math("MULTIPLY", dz, UPPER[0]))
    # measured round the sleeve, so the flower wraps it and shows from the front and from behind
    round_it = sleeve.math("MULTIPLY", sleeve.math("ARCTAN2", sleeve.math("DIVIDE", sleeve.math("SUBTRACT", sleeve.y, SHOULDER[1]), 0.325), sleeve.math("DIVIDE", outer, 0.247)), 0.300)
    cloth = flower(sleeve, teal, round_it, sleeve.math("SUBTRACT", 0.262, down), 0.360, 0.245, 0, sleeve.maprange(outer, 0.0, 0.01))
    shaded(sleeve, cloth, 0.85, "#6fa9a6", 0.08)

    hat = ds.Graph("Hat")
    shaded(hat, hat.mix("#fdca45", "#dd9c1e", hat.maprange(hat.nz, 0.10, -0.45)), 0.85, "#c99a52", 0.14)

    shorts = ds.Graph("Shorts")
    stitch = shorts.math("SUBTRACT", shorts.z, shorts.math("MULTIPLY", shorts.math("ABSOLUTE", shorts.x), 0.06))
    line = shorts.maprange(shorts.math("ABSOLUTE", shorts.math("SUBTRACT", stitch, 1.012)), 0.010, 0.004)
    shaded(shorts, shorts.mix("#deab61", "#b98440", shorts.math("MULTIPLY", line, 0.45)), 0.85, "#c08f58", 0.16)

    sock = ds.Graph("Sock")
    line = sock.maprange(sock.math("ABSOLUTE", sock.math("SUBTRACT", sock.z, 0.652)), 0.012, 0.004)
    shaded(sock, sock.mix("#f8f1ea", "#dccfc2", sock.math("MULTIPLY", line, 0.45)), 0.85, "#cdbdae", 0.12)

    return [skin.mat, nose.mat, flat("White", "#fbf8f5", 0.35, "#d8cbc4", 0.05), flat("Iris", "#5a2c14", 0.35, "#ffffff", 0.02), flat("Pupil", "#1d0f08", 0.35, "#ffffff", 0.02),
            flat("Mouth", "#861c12", 0.70, "#b89090", 0.10), flat("Teeth", "#fbf7f2", 0.40, "#d3c2b8", 0.04), flat("Tongue", "#e04c3c", 0.60, "#b07070", 0.05), hair.mat,
            flat("Brow", "#4a230b", 0.80, "#ffffff", 0.02), shirt.mat, sleeve.mat, hat.mat, flat("Band", "#ee5139", 0.80, "#c07060", 0.06), shorts.mat, sock.mat,
            flat("Sandal", "#8a4c25", 0.75, "#8c6a58", 0.08)]
