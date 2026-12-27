"""The old lady, a bank customer: 4.6 studs to the top of her hat, facing -Y, in the reference's A-pose.

    py -3 Art/kit/make.py OldLady [--bake]

Measured from Vault/Reference Images/characters/civilian_old_lady.png (150 pixels a stud, front, side and back view). Built
like the teller: skin and shoes are distance fields turned into even quads (kit/human.py), the coat, hat and glasses are
lofts. Her curls are separate balls with the buried halves removed. Mirrored left to right, except the curls over her
forehead, the flower, the coat's seam and the glint in her eyes.
"""
import math

TEX_SIZE = 1024
PREVIEW_RES = (900, 1000)

(SKIN, NOSE, WHITE, PUPIL, MOUTH, HAIR, FRAME, COAT, BUTTON, HAT, BAND, SHOE, SOLE, BROW, PETAL, YOLK) = range(16)

ARM = (0.6247, 0.0, -0.7809)                     # 39 degrees out from straight down
SHOULDER = (0.450, 0.100, 2.397)

# the coat: height, half width, front, back
COAT_ROWS = [(0.525, 0.790, -0.610, 0.650), (0.545, 0.845, -0.660, 0.700), (0.590, 0.882, -0.692, 0.732), (0.650, 0.896, -0.702, 0.742),
             (0.760, 0.888, -0.700, 0.733), (0.850, 0.872, -0.695, 0.713), (1.000, 0.843, -0.677, 0.682), (1.160, 0.800, -0.655, 0.652),
             (1.320, 0.760, -0.648, 0.615), (1.480, 0.717, -0.635, 0.580), (1.640, 0.672, -0.616, 0.545), (1.800, 0.620, -0.594, 0.513),
             (1.960, 0.562, -0.562, 0.473), (2.120, 0.495, -0.520, 0.427), (2.250, 0.460, -0.478, 0.392), (2.360, 0.432, -0.440, 0.362),
             (2.420, 0.395, -0.400, 0.330), (2.455, 0.330, -0.345, 0.290), (2.470, 0.240, -0.270, 0.240)]

# her curls: centre and radii. The first list is on both sides, the second only where it says
CURLS = [(0.705, 0.000, 3.580, 0.255, 0.280, 0.285), (0.790, 0.330, 3.490, 0.280, 0.310, 0.300), (0.870, 0.575, 3.330, 0.295, 0.300, 0.320),
         (0.690, 0.430, 2.990, 0.265, 0.310, 0.260), (0.335, 0.890, 3.360, 0.375, 0.265, 0.300), (0.545, 0.680, 2.950, 0.280, 0.290, 0.270),
         (0.255, 0.500, 2.820, 0.270, 0.290, 0.205),
         (0.640, 0.690, 3.440, 0.150, 0.150, 0.170)]                     # the last one only fills the gap between two others
FRINGE = [(-0.150, -0.460, 3.900, 0.275, 0.240, 0.205), (0.170, -0.480, 3.970, 0.155, 0.180, 0.150)]           # over the brim; the rest is under it
SINGLE = [(0.470, -0.330, 3.800, 0.275, 0.230, 0.235), (-0.500, -0.330, 3.790, 0.255, 0.230, 0.225), (0.0, 0.790, 2.945, 0.330, 0.290, 0.290)]

# ---------------------------------------------------------------- the R15 rig (kit/rig15.py), in the A-pose above

on_arm = lambda d: tuple(s + a * d for s, a in zip(SHOULDER, ARM))
RIG = {
    "joints": {"LowerTorso": (0, 0.0, 1.20), "UpperTorso": (0, -0.02, 1.68), "Head": (0, -0.04, 2.60),
               "UpperArm": SHOULDER, "LowerArm": on_arm(0.48), "Hand": on_arm(0.95),
               "UpperLeg": (0.320, -0.14, 0.58), "LowerLeg": (0.326, -0.14, 0.44), "Foot": (0.336, -0.11, 0.29)},
    # her hips sit very low and to the front: higher, the shoe that swings back comes out through the stiff coat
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
    "arm_turn": 4,                               # leaves them 35 degrees out, clear of the coat
    "points": {"HatAttachment": ("Head", (0, 0.41, 4.54)), "GripAttachment": ("Hand", (1.32, 0.10, 1.32)),
               "ShoulderAttachment": ("UpperArm", (0.55, 0.10, 2.52)), "BodyBackAttachment": ("UpperTorso", (0, 0.42, 2.12))},
    "root": {"size": [2.0, 2.0, 1.0], "centre": [0, 2.10, 0]},              # Roblox studs, HumanoidRootPart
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

        if (lo[2] + hi[2]) / 2 > 2.72:
            kind = "head"                        # curls, glasses, hat and all
            put(Head=1)
        elif hi[2] < 0.60 and lo[2] < 0.10:
            kind = "shoe"
            put(Foot=1)
        elif along[v].max() > 1.10 and lo[0] > 0.70:
            kind = "hand"
            hand = ramp(along[v], 0.90, 1.04)
            put(LowerArm=1 - hand, Hand=hand)
        elif along[v].max() > 0.80 and lo[0] > 0.20:
            kind = "sleeve"
            fore = ramp(along[v], 0.32, 0.64)
            put(UpperArm=1 - fore, LowerArm=fore)
        elif hi[2] < 1.10 and hi[0] < 0.60 and lo[2] < 0.45 and lo[0] > 0.05:
            kind = "leg"
            shin, foot = 1 - ramp(p[:, 2], 0.50, 0.62), 1 - ramp(p[:, 2], 0.40, 0.52)      # what shows of it goes with the shoe
            top = 0.95 * ramp(p[:, 2], 0.58, 0.72)       # its open end stays up in the coat when the thigh is level
            put(UpperLeg=(1 - shin) * (1 - top), LowerLeg=shin * (1 - foot), Foot=shin * foot)
            W[v, ix["LowerTorso"]] = top         # moves with the hips, but stays part of the leg
        else:
            kind = "coat"                        # the skirt of it is stiff, her chest bends; collar and buttons go along
            z = p[:, 2] if (hi - lo).max() > 0.40 else np.full(len(p), p[:, 2].mean())      # a button stays stiff
            low = 1 - 0.98 * ramp(z, 1.42, 2.00)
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

    def hoop(name, centre, u, v, ru, rv, r, segs, sides, mat):
        """A round bar bent into an ellipse."""
        centre, u, v = Vector(centre), Vector(u), Vector(v)
        w = u.cross(v).normalized()
        bm = bmesh.new()
        rows = []
        for i in range(segs):
            a = 2 * math.pi * i / segs
            p = centre + u * (ru * math.cos(a)) + v * (rv * math.sin(a))
            out_ = (u * (math.cos(a) / ru) + v * (math.sin(a) / rv)).normalized()
            rows.append([bm.verts.new(p + (out_ * math.cos(b) + w * math.sin(b)) * r) for b in (2 * math.pi * k / sides for k in range(sides))])
        for i in range(segs):
            a, b = rows[i], rows[(i + 1) % segs]
            for k in range(sides):
                bm.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k])).material_index = mat
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        obj = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(obj)
        return obj

    def ball(name, c, axes, r, segs, rows, mat, bottom=180):
        """A ball stretched along three axes, its pole on the third; bottom < 180 leaves the far side open."""
        c, (u, v, w) = Vector(c), (Vector(a) for a in axes)
        rings = []
        for i in range(1, rows + (bottom < 180)):
            a = math.radians(bottom) * i / rows
            rings.append(ds.ellipse_ring(c + w * (r[2] * math.cos(a)), u, v, r[0] * math.sin(a), r[1] * math.sin(a), segs))
        end = c - w * r[2] if bottom >= 180 else None
        return ds.loft(name, rings, [mat] * (len(rings) - 1), start=c + w * r[2], end=end)

    # ------------------------------------------------------------ head, neck and ears

    skull = stack([(2.565, 0, 0.120, -0.450, -0.050), (2.600, 0, 0.250, -0.550, 0.050), (2.660, 0, 0.375, -0.615, 0.140), (2.740, 0, 0.500, -0.675, 0.220),
                   (2.830, 0, 0.580, -0.735, 0.300), (2.930, 0, 0.630, -0.765, 0.360), (3.050, 0, 0.653, -0.755, 0.420), (3.200, 0, 0.655, -0.710, 0.470),
                   (3.400, 0, 0.632, -0.670, 0.500), (3.600, 0, 0.598, -0.650, 0.500), (3.800, 0, 0.550, -0.600, 0.480), (4.000, 0, 0.460, -0.480, 0.420),
                   (4.150, 0, 0.330, -0.340, 0.320), (4.220, 0, 0.200, -0.200, 0.200)], p=2.06)
    neck = sm.Cone((0, -0.060, 2.20), (0, -0.080, 2.80), 0.235, 0.235)
    skull_f = Field(lambda P: smin(skull(P), neck(P), 0.045), (-0.76, -0.88, 2.00), (0.76, 0.62, 4.30))
    head = quads("Head", skull_f, 900, SKIN, h=0.030)

    def on(field, x, z, lo=-1.4, hi=0.3):
        """Where a shape is, straight behind a point of the front view."""
        ys = np.linspace(lo, hi, 2401)
        inside = field(np.stack([np.full(2401, x), ys, np.full(2401, z)], 1)) < 0
        return np.array([x, ys[np.argmax(inside)], z])

    ear = sm.Ellipsoid((0.735, 0.140, 3.130), (0.140, 0.165, 0.200), axis=(0.10, 0.12, 1), side=(1, -0.30, -0.08))
    dish = sm.Ellipsoid((0.905, 0.095, 3.145), (0.115, 0.100, 0.130), axis=(0.10, 0.12, 1), side=(1, -0.40, -0.08))
    ear_f = Field(lambda P: smax(ear(P), -dish(P), 0.040), (0.50, -0.10, 2.86), (0.96, 0.40, 3.40), sym=False)
    both(cull(quads("Ear", ear_f, 280, SKIN, h=0.016, tries=2), (skull_f, 0.03)))

    # ------------------------------------------------------------ hair: a plain ball under a heap of curls

    flat_axes = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    core_c, core_r = (0, 0.400, 3.360), (0.860, 0.620, 0.660)
    everywhere = [(core_c, core_r)] + [((s * x, y, z), (a, b, c)) for x, y, z, a, b, c in CURLS for s in (1, -1)] + [((x, y, z), (a, b, c)) for x, y, z, a, b, c in SINGLE + FRINGE]
    fields = [Field(sm.Ellipsoid(c, r), *nowhere, sym=False) for c, r in everywhere]
    curls = []
    for i, (c, r) in enumerate(everywhere):
        curls.append(ball(f"Curl{i}", c, flat_axes, r, 20 if max(r) > 0.2 else 14, 11 if max(r) > 0.2 else 8, HAIR))

    # ------------------------------------------------------------ face

    nose = sm.Ellipsoid((0, -0.815, 3.130), (0.140, 0.146, 0.135))
    nose_f = Field(nose, (-0.2, -1.02, 2.94), (0.2, -0.60, 3.32))
    parts.append(cull(quads("Nose", nose_f, 170, NOSE, h=0.018, tries=2), (skull_f, 0.02)))

    # the eyes are shallow lenses; e_x, e_f, e_u: across, forward and up
    turn_out, lean = math.radians(19), math.radians(1)
    e_x = Vector((math.cos(turn_out), math.sin(turn_out), 0))
    e_f = Vector((math.sin(turn_out) * math.cos(lean), -math.cos(turn_out) * math.cos(lean), math.sin(lean)))
    e_u = e_f.cross(e_x)
    eye_r = (0.205, 0.075, 0.232)
    eye_c = Vector(on(skull_f, 0.292, 3.360)) + e_f * -0.004

    def lens(u, f, w):
        return eye_c + e_x * (u * eye_r[0]) + e_f * (f * eye_r[1]) + e_u * (w * eye_r[2])

    rings = []
    for ang in (100, 86, 70, 54, 38, 20):
        c, r = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        rings.append([lens(r * math.cos(2 * math.pi * i / 24), c, r * math.sin(2 * math.pi * i / 24)) for i in range(24)])
    both(cull(ds.loft("Eye", rings, [WHITE] * 5, start=None, end=lens(0, 1, 0)), (skull_f, 0.02)))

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
        """A spot lying on the eyeball, with a small rim so it never floats."""
        rings_ = [[on_eye(cx + rx * k * math.cos(2 * math.pi * i / segs), cz + rz * k * math.sin(2 * math.pi * i / segs), lift * rim)
                   for i in range(segs)] for k, rim in ((1.02, -1.0), (0.96, 1.0), (0.55, 1.0))]
        return ds.loft(name, rings_, [mat] * 2, start=None, end=on_eye(cx, cz, lift))

    both(dot("Pupil", 0.226, 3.325, 0.091, 0.126, 0.007, PUPIL, 20))
    glint = dot("Glint", 0.226 - 0.020, 3.388, 0.024, 0.030, 0.011, WHITE, 10)
    parts.append(mirrored(glint))
    bpy.data.objects.remove(glint)
    parts.append(dot("Glint", 0.226 + 0.004, 3.388, 0.024, 0.030, 0.011, WHITE, 10))

    pts = [on(skull_f, x, z) + np.array([0, -0.014, 0]) for x, z in ((0.185, 3.700), (0.250, 3.738), (0.325, 3.748), (0.405, 3.722), (0.472, 3.672))]
    both(tube("Brow", pts, [0.032, 0.048, 0.052, 0.046, 0.028], (0, 1, 0.2), 10, per=2, mat=BROW, flat=0.75))
    half = [(0.262, 2.950), (0.205, 2.896), (0.140, 2.858), (0.070, 2.835)]
    pts = [on(skull_f, x, z) + np.array([0, -0.002, 0]) for x, z in [(-x, z) for x, z in half] + [(0, 2.828)] + half[::-1]]
    parts.append(tube("Mouth", pts, [0.010, 0.016, 0.019, 0.020, 0.020, 0.020, 0.019, 0.016, 0.010], (0, 1, 0), 6, per=2, mat=MOUTH))

    # ------------------------------------------------------------ glasses

    a, tilt = math.radians(27), math.radians(3)
    g_u = Vector((math.cos(a), math.sin(a), 0))
    g_v = Vector((0, math.sin(tilt), math.cos(tilt)))
    g_v = (g_v - g_u * g_v.dot(g_u)).normalized()
    g_c = Vector((0.324, -0.690, 3.353))
    wide = 0.250 / math.cos(a)
    both(hoop("Rim", g_c, g_u, g_v, wide, 0.280, 0.030, 30, 8, FRAME))
    inner, outer = g_c - g_u * wide, g_c + g_u * wide
    parts.append(tube("Bridge", [(-inner.x + 0.004, inner.y + 0.004, 3.348), (0, inner.y - 0.012, 3.352), (inner.x - 0.004, inner.y + 0.004, 3.348)],
                      [0.032] * 3, (0, 1, 0), 10, per=2, mat=FRAME, flat=0.8))
    both(tube("Arm", [outer + Vector((-0.010, 0.0, 0.010)), outer + Vector((0.045, 0.030, 0.012)), (0.668, outer.y + 0.150, 3.355), (0.700, -0.100, 3.345),
                      (0.712, 0.060, 3.332), (0.705, 0.160, 3.315)], [0.032, 0.036, 0.032, 0.030, 0.030, 0.028], (0, 0, 1), 8, per=2, mat=FRAME))

    # ------------------------------------------------------------ the hat, tipped back 16 degrees: crown, band, brim and flower

    tip = math.radians(15.9)
    h_c, h_u, h_v, h_n = Vector((0, 0.227, 3.895)), Vector((1, 0, 0)), Vector((0, math.cos(tip), -math.sin(tip))), Vector((0, math.sin(tip), math.cos(tip)))
    TOP = 0.672
    dome = lambda h: (1 - (max(h, 0) / TOP) ** 2.9) ** (1 / 2.15)

    def round_hat(h, rx, ry, segs=36):
        return ds.ellipse_ring(h_c + h_n * h, h_u, h_v, rx, ry, segs)

    ups = [0.02, 0.16, 0.30, 0.38, 0.455, 0.52, 0.575, 0.617, 0.645, 0.662]
    parts.append(ds.loft("Crown", [round_hat(h, 0.648 * dome(h), 0.672 * dome(h)) for h in ups], [HAT] * (len(ups) - 1), start=None, end=h_c + h_n * TOP))
    rows = []
    for h, out_by in ((0.095, -0.020), (0.100, 0.012), (0.116, 0.020), (0.200, 0.021), (0.284, 0.020), (0.300, 0.012), (0.306, -0.014)):
        rows.append(round_hat(h, 0.648 * dome(h) + out_by, 0.672 * dome(h) + out_by))
    parts.append(ds.loft("Band", rows, [BAND] * 6, start=None, end=None))
    brim = [(0.050, 0.600, 0.620), (0.088, 0.640, 0.655), (0.082, 0.730, 0.735), (0.064, 0.815, 0.797), (0.032, 0.878, 0.840), (-0.012, 0.906, 0.862),
            (-0.052, 0.904, 0.860), (-0.086, 0.874, 0.830), (-0.100, 0.812, 0.775), (-0.092, 0.700, 0.680), (-0.060, 0.600, 0.600)]
    droop = lambda ring, k: [p - h_n * (0.045 * k * (p.x / 0.89) ** 2) for p in ring]
    parts.append(ds.loft("Brim", [droop(round_hat(h, x, y), min(x / 0.86, 1) ** 4) for h, x, y in brim], [HAT] * (len(brim) - 1), start=None, end=None))

    def on_crown(turn, h, lift):
        """A point on the crown, turn degrees from the front toward her left, and the way out of it."""
        def at(t, hh):
            return h_c + h_n * hh + h_u * (0.648 * dome(hh) * math.sin(t)) - h_v * (0.672 * dome(hh) * math.cos(t))
        t = math.radians(turn)
        q = at(t, h)
        n = (at(t + 0.01, h) - q).cross(at(t, h + 0.004) - q).normalized()
        return q + n * lift, n

    f_c, f_n = on_crown(37, 0.272, 0.030)
    f_u = Vector((0, 0, 1)).cross(f_n).normalized()
    f_v = f_n.cross(f_u)
    for i in range(5):
        a = math.radians(90 + 72 * i)
        d, s = f_u * math.cos(a) + f_v * math.sin(a), f_v * math.cos(a) - f_u * math.sin(a)
        w = (f_n + d * 0.10).normalized()
        parts.append(ball(f"Petal{i}", f_c + d * 0.166 + f_n * 0.014, (s, w.cross(s) * -1, w), (0.112, 0.134, 0.062), 14, 7, PETAL))
    parts.append(ball("Yolk", f_c + f_n * 0.046, (f_u, f_v, f_n), (0.112, 0.112, 0.074), 16, 6, YOLK, bottom=110))

    # ------------------------------------------------------------ the coat: rings round her, from the hem to the neck

    cols = list(zip(*COAT_ROWS))
    c_w, c_f, c_b = (pchip(cols[0], c) for c in cols[1:])
    P_COAT = 2.25

    def coat_ring(z, w, f, b, segs=44):
        ring = []
        for i in range(segs):
            t = 2 * math.pi * i / segs
            s, c_ = math.sin(t), math.cos(t)
            x = w * math.copysign(abs(s) ** (2 / P_COAT), s)
            rise = 0.030 * (x / 0.88) ** 2 * min(max((0.95 - z) / 0.35, 0), 1)        # the hem hangs lowest in the middle
            ring.append(Vector((x, (f + b) / 2 - (b - f) / 2 * math.copysign(abs(c_) ** (2 / P_COAT), c_), z + rise)))
        return ring

    under = [(1.050, 0.600, -0.450, 0.490), (0.560, 0.735, -0.560, 0.600)]              # up inside, so nobody sees through her from below
    rows = [coat_ring(*r) for r in under + COAT_ROWS]
    parts.append(ds.loft("Coat", rows, [COAT] * (len(rows) - 1), start=(0, 0.02, 1.080), end=(0, 0, 2.474)))

    def coat_fn(P):
        z = np.clip(P[:, 2], 0.53, 2.47)
        w, f, b = c_w(z), c_f(z), c_b(z)
        x, y = P[:, 0], P[:, 1] - (f + b) / 2
        r = np.maximum((np.abs(x / w) ** P_COAT + np.abs(y * 2 / (b - f)) ** P_COAT) ** (1 / P_COAT), 1e-3)
        return np.maximum(np.maximum(np.hypot(x, y), 1e-3) * (1 - 1 / r), P[:, 2] - 2.47)

    coat_f = Field(coat_fn, *nowhere)

    def chest(x, z, lift):
        """A point on her front, lifted off the coat, and the way out of it."""
        q = on(coat_f, x, z)
        e = np.eye(3) * 2e-3
        n = Vector(coat_f(q + e) - coat_f(q - e)).normalized()
        return Vector(q) + n * lift, n

    for i, (z, r) in enumerate(((2.262, 0.097), (1.907, 0.108), (1.487, 0.110), (1.040, 0.110))):
        c, n = chest(0, z, 0.036 if i == 0 else 0.0)
        up = Vector((1, 0, 0)).cross(n).normalized()
        prof = [(0.86, -0.02), (0.97, 0.012), (1.0, 0.036), (0.94, 0.062), (0.76, 0.082), (0.45, 0.094)]
        parts.append(ds.loft(f"Button{i}", [ds.ellipse_ring(c + n * h, (1, 0, 0), up, r * k, r * k * 1.04, 18) for k, h in prof], [BUTTON] * 5, start=None, end=c + n * 0.097))

    # the collar: two round flaps that meet in front and run round her neck as one band
    tops = [(0.016, -0.432, 2.440), (0.110, -0.385, 2.515), (0.225, -0.325, 2.570), (0.310, -0.190, 2.615), (0.335, 0.000, 2.650), (0.275, 0.160, 2.665), (0.145, 0.232, 2.665), (0.0, 0.252, 2.664)]
    lows = [(0.024, -0.448, 2.424), (0.100, -0.520, 2.310), (0.250, -0.505, 2.255), (0.400, -0.410, 2.290), (0.495, -0.220, 2.370), (0.530, 0.010, 2.400), (0.475, 0.190, 2.390), (0.290, 0.305, 2.365), (0.0, 0.340, 2.350)]
    flap = []
    n_ = 24
    t_path, l_path = ds.spline(tops, 6), ds.spline(lows, 6)
    pick = lambda path, k: path[round(k * (len(path) - 1) / n_)]
    for k in range(n_ + 1):
        t, b = pick(t_path, k), pick(l_path, k)
        outward = Vector((t.x + b.x, t.y + b.y + 0.10, 0.45)).normalized()
        m = (t + b) / 2 + outward * 0.030
        down = (b - t).normalized()
        flap.append([t - outward * 0.040, t + outward * 0.022, t.lerp(m, 0.5) + outward * 0.042, m + outward * 0.046, m.lerp(b, 0.6) + outward * 0.050,
                     b + outward * 0.040, b + outward * 0.018 + down * 0.020, b - outward * 0.012 + down * 0.022, b - outward * 0.060])
    for ring in (flap[-1],):                      # the back edge lies on the mirror plane
        for p in ring:
            p.x = 0.0
    both(ds.loft("Collar", flap, [COAT] * (len(flap) - 1), end=None))

    # ------------------------------------------------------------ sleeves and hands

    s0, arm_v = np.array(SHOULDER), np.array(ARM)
    a_out = (-ARM[2], 0, ARM[0])

    def along(d, r, ry, segs=22):
        return ds.ellipse_ring(s0 + arm_v * d, a_out, (0, 1, 0), r, ry, segs)

    rows = [ds.ellipse_ring(s0 + np.array((-0.150, -0.02, 0.0)), (0, 0, 1), (0, 1, 0), 0.110, 0.130, 22), along(0.02, 0.145, 0.195)]
    rows += [along(*r) for r in ((0.120, 0.172, 0.220), (0.240, 0.188, 0.232), (0.360, 0.198, 0.236), (0.440, 0.203, 0.238), (0.520, 0.206, 0.240), (0.640, 0.211, 0.243),
                                 (0.780, 0.219, 0.247), (0.900, 0.227, 0.252), (0.945, 0.227, 0.252), (0.966, 0.216, 0.242), (0.968, 0.190, 0.220), (0.880, 0.160, 0.190))]
    both(ds.loft("Sleeve", rows, [COAT] * (len(rows) - 1), start=tuple(s0 + np.array((-0.180, -0.02, 0.0))), end=None))

    # the teller's hand, a little smaller and shorter
    t_wrist, wrist, size = np.array((0.993, 0.092, 2.006)), s0 + arm_v * 0.975, np.array((1.02, 0.93, 0.815))
    t_arm = np.array((0.60, 0.0, -0.80))
    limb = [(sm.Cone(t_wrist - t_arm * 0.22, t_wrist, 0.172, 0.172, flat=1.16), 0.0),
            (sm.Cone(t_wrist + t_arm * 0.03, (1.160, 0.100, 1.850), 0.170, 0.186, flat=1.28), 0.05),
            (sm.Ellipsoid((1.222, 0.108, 1.775), (0.170, 0.248, 0.215), axis=(0.42, 0, -0.91), side=(0.91, 0, 0.42)), 0.06)]
    fingers = [((1.205, -0.052, 1.700), (1.216, -0.062, 1.428), 0.088, 0.084), ((1.285, 0.118, 1.690), (1.292, 0.124, 1.412), 0.088, 0.084),
               ((1.345, 0.280, 1.700), (1.380, 0.298, 1.488), 0.083, 0.079)]
    thumb = [sm.Cone((1.055, -0.020, 1.870), (0.972, -0.128, 1.735), 0.108, 0.092), sm.Cone((0.972, -0.128, 1.735), (0.955, -0.164, 1.606), 0.092, 0.084)]

    def hand_fn(P):
        P, d = t_wrist + (P - wrist) / size, None
        for shape, k in limb:
            d = shape(P) if d is None else smin(d, shape(P), max(k, 1e-3))
        f = np.full(len(P), 10.0)
        for p, q, ra, rb in fingers:
            f = smin(f, sm.Cone(p, q, ra, rb)(P), 0.004)
        return smin(smin(d, f, 0.028), smin(thumb[0](P), thumb[1](P), 0.03), 0.040) * 0.88

    box = [wrist + (np.array(c) - t_wrist) * size for c in ((0.74, -0.32, 1.32), (1.54, 0.46, 2.32))]
    hand = quads("Hand", Field(hand_fn, *box, sym=False), 900, SKIN, h=0.013, tries=5)
    cull(hand, (Field(lambda P: (P - s0) @ arm_v - 0.890, *nowhere, sym=False), 0.0))
    both(hand)

    # ------------------------------------------------------------ legs and shoes

    leg = stack([(0.150, 0.336, 0.180, -0.225, 0.270), (0.300, 0.332, 0.184, -0.235, 0.280), (0.420, 0.328, 0.188, -0.245, 0.300), (0.600, 0.325, 0.190, -0.245, 0.320),
                 (0.800, 0.318, 0.190, -0.240, 0.325), (0.980, 0.312, 0.190, -0.240, 0.320)], p=2.1, k=0.03)
    foot_f = Field(leg, (0.06, -0.36, 0.08), (0.60, 0.44, 1.04), sym=False)
    foot = quads("Leg", foot_f, 260, SKIN, h=0.020)
    yaw = math.radians(13)
    toe, side = np.array((math.sin(yaw), -math.cos(yaw), 0)), np.array((math.cos(yaw), math.sin(yaw), 0))
    centre, half_l, half_w = np.array((0.392, -0.085, 0.0)), 0.478, 0.296
    rim = pchip([-1.1, -0.95, -0.60, -0.15, 0.15, 0.45, 0.60], [0.335, 0.332, 0.318, 0.316, 0.345, 0.430, 0.520])

    def shoe_fn(P):
        q = P - centre
        l, w, z = q @ toe / half_l, q @ side / half_w, P[:, 2] - 0.110
        up_, down = np.maximum(z, 0) / np.interp(l, [-0.6, 0.2], [0.330, 0.295]), np.maximum(-z, 0) / 0.30
        r = np.maximum((np.abs(l) ** np.interp(l, [-0.5, 0.1], [3.4, 2.15]) + np.abs(w) ** np.interp(l, [0.0, 0.7], [2.5, 2.15]) + up_ ** 2.2 + down ** 2.4) ** (1 / 2.35), 1e-3)
        rad = np.maximum(np.linalg.norm(np.stack([l * half_l, w * half_w, z]), axis=0), 1e-3)
        return smax(smax(rad * (1 - 1 / r), 0.040 - P[:, 2], 0.020), P[:, 2] - rim(l), 0.045)

    shoe_f = Field(shoe_fn, (0.02, -0.66, -0.02), (0.78, 0.48, 0.52), sym=False)
    shoe = quads("Shoe", shoe_f, 620, SHOE, h=0.014)

    def sole_ring(z, k):
        ring = []
        for i in range(30):
            t = 2 * math.pi * i / 30
            c_, s = math.cos(t), math.sin(t)
            p = 2.4 if c_ > 0 else 2.9
            l, w = math.copysign(abs(c_) ** (2 / p), c_), math.copysign(abs(s) ** (2 / p), s)
            ring.append(Vector(centre + toe * (l * (half_l + k)) + side * (w * (half_w + k))) + Vector((0, 0, z)))
        return ring

    sole = ds.loft("Sole", [sole_ring(z, k) for z, k in ((0.0, -0.030), (0.004, -0.006), (0.018, 0.004), (0.056, 0.005), (0.068, -0.004), (0.070, -0.040))], [SOLE] * 5, start="flat", end="flat")

    # ------------------------------------------------------------ hide what is buried, then one mesh

    print("[make] rim clear of the skin:", round(float(min(skull_f(sm._get_co(next(o for o in parts if o.name == "Rim"))))), 3))
    hat_f = Field(lambda P: smax(((P - np.array(h_c)) @ np.array(h_n)) * -1 + 0.03, sm.Ellipsoid(h_c, (0.62, 0.64, 0.64), axis=h_n, side=h_u)(P), 0.02), *nowhere, sym=False)
    def cull_whole(obj, *hiders):
        """Like cull, but the middles of a face and of its edges have to be buried too: a face can span the gap between two curls."""
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        gone = []
        for f in bm.faces:
            v = [np.array(q.co) for q in f.verts]
            spots = np.array(v + [(a + b) / 2 for a, b in zip(v, v[1:] + v[:1])] + [sum(v) / len(v)])
            if np.any([field(spots) < -depth for field, depth in hiders], axis=0).all():
                gone.append(f)
        bmesh.ops.delete(bm, geom=gone, context="FACES")
        bm.to_mesh(obj.data)
        bm.free()

    def over(P):
        """How far a point is above the lowest place the brim allows there."""
        q = np.asarray(P) - np.array(h_c)
        out_by = np.hypot(q[:, 0] / 0.906, q @ np.array(h_v) / 0.862)
        return q @ np.array(h_n) - (-0.080 - 0.045 * np.clip(np.abs(q[:, 0]) / 0.89, 0, 1) ** 2 + 0.5 * np.clip((out_by - 0.97) / 0.16, 0, 1))

    pressed = [(lambda P, f=f: np.maximum(f(P), over(P))) if k < len(fields) - len(FRINGE) else f for k, f in enumerate(fields)]
    for i, o in enumerate(curls):
        if i < len(curls) - len(FRINGE):         # the brim presses the hair down
            sm._set_co(o, sm._get_co(o) - np.maximum(over(sm._get_co(o)), 0)[:, None] * np.array(h_n))
        others = [(f, 0.012 if k else 0.040) for k, f in enumerate(pressed) if k != i]       # the big ball's flat faces lie deeper than its round shape
        cull_whole(o, *others, (skull_f, 0.04), (hat_f, 0.0))
    curls = [o for o in curls if len(o.data.polygons)]
    cull(head, *((f, 0.05) for f in fields), (Field(lambda P: P[:, 2] - 2.36, *nowhere), 0.0), (coat_f, 0.05))
    for o in parts:
        if o.name.startswith("Ear"):
            cull(o, *((f, 0.03) for f in fields))
    cull(foot, (shoe_f, 0.02), (Field(lambda P: 0.94 - P[:, 2], *nowhere), 0.0))
    cull(shoe, (foot_f, 0.025))
    parts.append(head)
    parts.extend(curls)
    both(foot)
    both(shoe)
    both(sole)

    counts = {}
    for o in parts:
        key = o.name.rstrip("0123456789").replace("_R", "")
        counts[key] = counts.get(key, 0) + ds.tris(o)
    print("[make] triangles:", counts)
    mats = materials(ds)
    for o in parts:                              # joining keeps each face's slot only if every part has the slots
        ds.set_materials(o, mats)
    her = ds.join(parts, "OldLady")
    ds.smooth(her, 50)

    def detail(face):
        """Texture space by what players look at: the face most, the soles least."""
        c_, m = face.center, face.material_index
        if m == SKIN and c_.z > 2.6 and c_.y < 0.0:
            return 1.8
        if m == SKIN and 0.9 < c_.z < 1.7 and c_.y < 0.02 and abs(c_.x) < 1.16:
            return 0.95                          # the thumb: a patch of its own, or it lands on the fingers in the texture
        if m in (WHITE, PUPIL, MOUTH, NOSE, BROW, PETAL, YOLK):
            return 1.4
        if c_.z < 0.03 and face.normal.z < -0.8 or m == COAT and face.normal.z < -0.5:
            return 0.25
        return 0.9

    ds.unwrap_weighted(her, detail, size=TEX_SIZE)
    return her


def materials(ds):
    """Flat colours with a soft painted shadow where shapes meet, in slot order."""
    def shaded(g, color, rough, shade, reach=0.16, strength=1.0):
        ao = g.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 16
        ao.inputs["Distance"].default_value = reach
        dark = g.ramp(ao.outputs["AO"], [(0.0, "#ffffff"), (0.04, "#ffffff"), (0.14, shade), (1.0, "#ffffff")])
        return g.finish(g.mix(color, dark, strength, "MULTIPLY"), rough)

    def flat(name, color, rough, shade, reach=0.16):
        return shaded(ds.Graph(name), color, rough, shade, reach)

    # the seam where her coat closes, on her left of the buttons
    coat = ds.Graph("Coat")
    seam = coat.maprange(coat.math("ABSOLUTE", coat.math("SUBTRACT", coat.x, 0.157)), 0.010, 0.004)
    seam = coat.math("MULTIPLY", coat.math("MULTIPLY", seam, coat.math("LESS_THAN", coat.y, -0.20)), coat.math("LESS_THAN", coat.z, 2.300))
    # where her sleeves touch the coat a painted shadow would stay behind as a dark V when she lifts her arms
    under_arm = coat.math("MULTIPLY", coat.maprange(coat.math("ABSOLUTE", coat.x), 0.24, 0.36), coat.maprange(coat.z, 2.36, 2.28))
    shaded(coat, coat.mix("#ea6079", "#b93d58", seam), 0.85, "#c0798c", 0.08, coat.math("SUBTRACT", 1.0, coat.math("MULTIPLY", under_arm, 0.92)))

    # skin: darker in the bowl of the ear, and two small laughter lines on each cheek
    skin = ds.Graph("Skin")
    bowl = [skin.maprange(v, c - r, c + r, -1.0, 1.0, clamp=False) for v, c, r in ((skin.math("ABSOLUTE", skin.x), 0.820, 0.110), (skin.y, 0.100, 0.100), (skin.z, 3.145, 0.140))]
    far = skin.math("ADD", skin.math("ADD", *(skin.math("MULTIPLY", v, v) for v in bowl[:2])), skin.math("MULTIPLY", bowl[2], bowl[2]))
    color = skin.mix("#ffc695", "#f6b486", skin.maprange(far, 1.05, 0.35))
    front = skin.math("LESS_THAN", skin.y, -0.30)
    side = skin.math("ABSOLUTE", skin.x)
    for cx, cz, r, below in ((0.385, 2.945, 0.064, 2.998), (0.262, 2.912, 0.058, 2.972)):
        dx, dz = skin.math("SUBTRACT", side, cx), skin.math("SUBTRACT", skin.z, cz)
        dist = skin.math("SQRT", skin.math("ADD", skin.math("MULTIPLY", dx, dx), skin.math("MULTIPLY", dz, dz)))
        line = skin.maprange(skin.math("ABSOLUTE", skin.math("SUBTRACT", dist, r)), 0.013, 0.003)
        line = skin.math("MULTIPLY", line, skin.maprange(dx, 0.006, 0.030))
        line = skin.math("MULTIPLY", line, skin.maprange(skin.z, 2.880, 2.900))
        color = skin.mix(color, "#ee9f70", skin.math("MULTIPLY", line, front))
    shaded(skin, color, 0.85, "#f2b896", 0.09)

    return [skin.mat, flat("Nose", "#ffb083", 0.80, "#f09a78", 0.11), flat("White", "#fdf6f0", 0.35, "#dccfcb", 0.08),
            flat("Pupil", "#1c0f0a", 0.35, "#ffffff", 0.02), flat("Mouth", "#c8371f", 0.85, "#ffffff", 0.02), flat("Hair", "#f3eff4", 0.85, "#c2b8c8", 0.22),
            flat("Frame", "#8f1230", 0.45, "#ffffff", 0.02), coat.mat, flat("Button", "#8e1234", 0.60, "#a06478", 0.08),
            flat("Hat", "#ea6079", 0.85, "#c0798c"), flat("Band", "#a81840", 0.80, "#a06478", 0.08), flat("Shoe", "#8a4f34", 0.60, "#94786c"),
            flat("Sole", "#70402a", 0.75, "#94786c", 0.08), flat("Brow", "#bdb4b8", 0.80, "#ffffff", 0.02), flat("Petal", "#fffaf2", 0.80, "#d8cfc4", 0.10),
            flat("Yolk", "#ffc91a", 0.75, "#e0a030", 0.06)]
