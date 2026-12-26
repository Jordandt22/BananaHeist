"""The bank teller: 5.2 studs to the top of her bun, facing -Y, in the reference's A-pose.

    py -3 Art/kit/make.py Teller [--bake]

Measured from Vault/Reference Images/characters/civilian_teller.png (125 pixels a stud, front and side view). Built like
the manager: soft shapes are distance fields turned into even quads (kit/human.py), hard ones are lofts. Mirrored left to
right, except her parting, the badge and the glint in her eyes.
"""
import math

TEX_SIZE = 1024
PREVIEW_RES = (900, 1000)

(SKIN, NOSE, WHITE, PUPIL, MOUTH, HAIR, FRAME, VEST, SHIRT, SKIRT, SHOE, GOLD, BOW, BROW) = range(14)

ARM = (0.60, 0.0, -0.80)                         # 37 degrees out from straight down
SHOULDER = (0.405, 0.07, 2.79)

# the waistcoat: height, half width, front, back
VEST_ROWS = [(1.900, 0.520, -0.462, 0.392), (2.000, 0.512, -0.455, 0.380), (2.100, 0.490, -0.435, 0.350), (2.200, 0.455, -0.415, 0.315),
             (2.300, 0.424, -0.405, 0.285), (2.400, 0.407, -0.402, 0.265), (2.500, 0.404, -0.406, 0.258), (2.600, 0.398, -0.408, 0.266),
             (2.700, 0.390, -0.398, 0.282), (2.800, 0.383, -0.376, 0.295), (2.900, 0.380, -0.338, 0.296), (3.000, 0.383, -0.285, 0.276),
             (3.060, 0.384, -0.248, 0.250), (3.100, 0.364, -0.222, 0.226), (3.135, 0.318, -0.196, 0.202), (3.165, 0.245, -0.170, 0.176),
             (3.180, 0.170, -0.140, 0.140)]


# ---------------------------------------------------------------- the R15 rig (kit/rig15.py), in the A-pose above

on_arm = lambda d: tuple(s + a * d for s, a in zip(SHOULDER, ARM))
RIG = {
    "joints": {"LowerTorso": (0, 0.0, 1.55), "UpperTorso": (0, -0.03, 2.05), "Head": (0, -0.05, 3.20),
               "UpperArm": SHOULDER, "LowerArm": on_arm(0.50), "Hand": on_arm(0.98),
               "UpperLeg": (0.262, 0.08, 1.05), "LowerLeg": (0.292, 0.09, 0.66), "Foot": (0.306, 0.10, 0.30)},
    # her hips sit low on purpose: the game's clips lift the thigh far, and with longer thighs her knees come through the skirt
    "poses": {"step": {"LeftUpperLeg": (-50, 0, 0), "LeftLowerLeg": (45, 0, 0), "RightUpperLeg": (32, 0, 0), "RightLowerLeg": (25, 0, 0),
                       "LeftUpperArm": (32, 0, 0), "RightUpperArm": (-32, 0, 0)},
              "run": {"LeftUpperLeg": (-75, 0, 0), "LeftLowerLeg": (75, 0, 0), "RightUpperLeg": (35, 0, 0), "RightLowerLeg": (80, 0, 0),
                      "LeftUpperArm": (45, 0, 0), "RightUpperArm": (-45, 0, 0), "UpperTorso": (-8, 0, 0)}},
    "arm_turn": 8,                               # leaves them 29 degrees out, 0.1 clear of the skirt
    "points": {"HatAttachment": ("Head", (0, -0.05, 4.98)), "GripAttachment": ("Hand", (1.24, 0.10, 1.60)),
               "ShoulderAttachment": ("UpperArm", (0.52, 0.07, 2.94)),
               "BodyBackAttachment": ("UpperTorso", (0, 0.296, 2.85))},     # where her back is upright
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

        if (lo[2] + hi[2]) / 2 > 3.40:
            kind = "head"                        # hair, glasses and all, turning in the collar
            put(Head=1)
        elif hi[2] < 0.45:
            kind = "shoe"
            put(Foot=1)
        elif along[v].max() > 1.30 and lo[0] > 0.70:
            kind = "hand"
            hand = ramp(along[v], 0.95, 1.10)
            put(LowerArm=1 - hand, Hand=hand)
        elif along[v].max() > 0.80 and lo[0] > 0.20:
            kind = "sleeve"
            fore = ramp(along[v], 0.34, 0.66)    # all of it turns: holding the armhole end still twists it into folds
            put(UpperArm=1 - fore, LowerArm=fore)
        elif hi[2] < 1.45 and hi[0] < 0.75 and lo[2] < 0.30:
            kind = "leg"
            shin, foot = 1 - ramp(p[:, 2], 0.52, 0.80), 1 - ramp(p[:, 2], 0.24, 0.40)
            top = 0.95 * ramp(p[:, 2], 1.04, 1.24)       # its open end stays up in the skirt when the thigh is level
            put(UpperLeg=(1 - shin) * (1 - top), LowerLeg=shin * (1 - foot), Foot=shin * foot)
            W[v, ix["LowerTorso"]] = top         # moves with the hips, but stays part of the leg
        elif hi[2] < 2.30 and lo[2] < 1.20:
            kind = "skirt"                       # stiff: her legs swing inside it (see the hips in RIG)
            put(LowerTorso=1)
        else:
            kind = "waistcoat and shirt"         # everything on the chest bends the same way, so nothing slides apart
            z = p[:, 2] if (hi - lo).max() > 0.40 else np.full(len(p), p[:, 2].mean())      # a button stays stiff
            low = 0.95 * (1 - ramp(z, 1.98, 2.40))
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

    def refine(obj, field, near):
        """Halves the quads where near(points) is true, so a line where two shapes meet runs clean."""
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.verts.ensure_lookup_table()
        there, count = near(np.array([v.co[:] for v in bm.verts])), len(bm.verts)
        bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if there[e.verts[0].index] and there[e.verts[1].index]], cuts=1, use_grid_fill=True)
        bm.verts.ensure_lookup_table()
        new = bm.verts[count:]
        for v, co in zip(new, field.project([v.co[:] for v in new], 4)):
            v.co = co
        bm.to_mesh(obj.data)
        bm.free()

    # ------------------------------------------------------------ head, neck and ears

    skull = stack([(3.285, 0, 0.170, -0.400, 0.030), (3.330, 0, 0.265, -0.480, 0.085), (3.400, 0, 0.350, -0.535, 0.140),
                   (3.500, 0, 0.432, -0.585, 0.200), (3.600, 0, 0.490, -0.608, 0.240), (3.700, 0, 0.527, -0.614, 0.290),
                   (3.800, 0, 0.548, -0.606, 0.340), (4.000, 0, 0.560, -0.592, 0.430), (4.150, 0, 0.555, -0.584, 0.480),
                   (4.300, 0, 0.540, -0.574, 0.510), (4.450, 0, 0.510, -0.548, 0.510), (4.600, 0, 0.460, -0.500, 0.470),
                   (4.750, 0, 0.385, -0.420, 0.390), (4.850, 0, 0.290, -0.320, 0.290)], p=2.06)
    neck = sm.Cone((0, -0.050, 2.98), (0, -0.056, 3.42), 0.152, 0.152)
    skull_f = Field(lambda P: smin(skull(P), neck(P), 0.045), (-0.66, -0.72, 2.80), (0.66, 0.60, 4.96))
    head = quads("Head", skull_f, 860, SKIN, h=0.028)

    def on(field, x, z, lo=-1.4, hi=0.3):
        """Where a shape is, straight behind a point of the front view."""
        ys = np.linspace(lo, hi, 2401)
        inside = field(np.stack([np.full(2401, x), ys, np.full(2401, z)], 1)) < 0
        return np.array([x, ys[np.argmax(inside)], z])

    ear = sm.Ellipsoid((0.640, 0.268, 3.862), (0.146, 0.172, 0.220), axis=(0.12, 0.16, 1), side=(1, -0.30, -0.08))
    dish = sm.Ellipsoid((0.830, 0.215, 3.880), (0.130, 0.115, 0.155), axis=(0.12, 0.16, 1), side=(1, -0.40, -0.08))
    ear_f = Field(lambda P: smax(ear(P), -dish(P), 0.040), (0.40, 0.02, 3.56), (0.90, 0.54, 4.18), sym=False)
    both(cull(quads("Ear", ear_f, 280, SKIN, h=0.016, tries=2), (skull_f, 0.03)))

    # ------------------------------------------------------------ hair: one mass swept to her left, a lobe on her right, a bun

    cap = stack([(3.462, 0, 0.165, 0.180, 0.350), (3.520, 0, 0.280, 0.140, 0.450), (3.600, 0, 0.400, 0.020, 0.548),
                 (3.700, 0, 0.510, -0.220, 0.640), (3.800, 0, 0.592, -0.330, 0.715), (3.900, 0, 0.652, -0.430, 0.763),
                 (4.000, 0, 0.704, -0.520, 0.792), (4.100, 0, 0.742, -0.580, 0.807), (4.200, 0, 0.762, -0.620, 0.812),
                 (4.300, 0, 0.758, -0.635, 0.800), (4.400, 0, 0.738, -0.632, 0.770), (4.500, 0, 0.700, -0.618, 0.722),
                 (4.600, 0, 0.645, -0.592, 0.660), (4.700, 0, 0.570, -0.550, 0.580), (4.800, 0, 0.472, -0.490, 0.472),
                 (4.900, 0, 0.330, -0.390, 0.310), (4.960, 0, 0.200, -0.280, 0.160), (4.990, 0, 0.090, -0.180, 0.020)], p=2.05, k=0.05)
    turn = lambda P: np.degrees(np.arctan2(P[:, 0], -(P[:, 1] + 0.02)))        # 0 in front, 90 at her left ear, -90 at the right
    BURN = ([82, 86, 89, 92, 95, 99, 104, 109, 180], [4.290, 4.180, 4.060, 3.940, 3.840, 3.800, 3.850, 4.015, 4.015])
    LEFT = pchip([-180, -112, -100, -90, -75, -60, -28, -16, 0, 26, 47, 66, 78] + BURN[0],
                 [4.01, 4.01, 4.20, 4.52, 4.80, 4.90, 4.80, 4.695, 4.612, 4.520, 4.445, 4.390, 4.340] + BURN[1])
    RIGHT = pchip([0, 12, 18, 37, 55, 70, 79] + BURN[0], [4.86, 4.75, 4.670, 4.500, 4.400, 4.335, 4.300] + BURN[1])

    def thin(P):
        a_ = np.abs(turn(P))
        return 0.050 * np.clip((4.30 - P[:, 2]) / 0.24, 0, 1) * np.clip((a_ - 60) / 20, 0, 1) * np.clip((116 - a_) / 10, 0, 1)

    def behind(P):
        return 0.205 + 0.10 * np.clip((3.66 - P[:, 2]) / 0.2, -0.5, 0) - P[:, 1]              # below the ears only the back is hair

    parting = pchip([4.60, 4.69, 4.83, 4.93, 5.00], [-0.090, -0.155, -0.268, -0.262, -0.200])

    def sweep_fn(P):
        """The big mass: whole at the back and on her left; on her right it steps down under the other lobe."""
        a = turn(P)
        keep = smin(LEFT(a) - P[:, 2], behind(P), 0.03)
        t, f = np.clip((parting(P[:, 2]) + 0.012 - P[:, 0]) / 0.15, 0, 1), np.clip((P[:, 1] + 0.20) / 0.40, 0, 1)
        return smax(cap(P) + thin(P) + 0.165 * t * t * (3 - 2 * t) * (1 - f * f * (3 - 2 * f)), keep, 0.095)

    def lobe_fn(P):
        a = -turn(P)
        keep = np.where((a > 0) & (a < 180), RIGHT(np.clip(a, 0, 180)), 4.86) - P[:, 2]
        back = P[:, 1] - 0.30                                                          # it dives under the mass there
        dip = thin(P) + 0.012 + 0.045 * np.clip((P[:, 1] - 0.04) / 0.30, 0, 1) + 0.024 * np.clip((P[:, 0] + 0.52) / 0.26, 0, 1)
        return smax(smax(smax(cap(P) + dip, keep, 0.095), back, 0.05), P[:, 0] + 0.10, 0.10)

    box = ((-0.86, -0.72, 3.36), (0.86, 0.90, 5.06))
    sweep_f, lobe_f = Field(sweep_fn, *box, sym=False), Field(lobe_fn, (-0.86, -0.72, 3.90), (0.06, 0.42, 5.02), sym=False)
    sweep = quads("HairSweep", sweep_f, 1600, HAIR, h=0.030)
    lobe = quads("HairLobe", lobe_f, 580, HAIR, h=0.026)
    strip = lambda wide: lambda P: (np.abs(P[:, 0] - parting(P[:, 2]) + 0.050) < wide) & (P[:, 2] > 4.56) & (P[:, 1] < 0.12)
    for wide in (0.170, 0.110):
        refine(sweep, sweep_f, strip(wide))
    refine(lobe, lobe_f, strip(0.130))
    bun_f = Field(sm.Ellipsoid((0, 0.630, 4.780), (0.462, 0.436, 0.424), axis=(0, 0.35, 1)), (-0.56, 0.10, 4.26), (0.56, 1.16, 5.30))
    bun = quads("Bun", bun_f, 460, HAIR, h=0.030, tries=2)

    # ------------------------------------------------------------ face

    nose = sm.Ellipsoid((0, -0.668, 3.785), (0.131, 0.166, 0.131), axis=(0, 0.06, 1))
    nose_f = Field(nose, (-0.2, -0.9, 3.60), (0.2, -0.40, 3.97))
    parts.append(cull(quads("Nose", nose_f, 170, NOSE, h=0.018, tries=2), (skull_f, 0.02)))

    # the eyes are shallow lenses; e_x, e_f, e_u: across, forward and up
    out, lean = math.radians(13), math.radians(2)
    e_x = Vector((math.cos(out), math.sin(out), 0))
    e_f = Vector((math.sin(out) * math.cos(lean), -math.cos(out) * math.cos(lean), math.sin(lean)))
    e_u = e_f.cross(e_x)
    eye_r = (0.156, 0.062, 0.196)
    eye_c = Vector(on(skull_f, 0.236, 4.030)) + e_f * -0.002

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

    both(dot("Pupil", 0.181, 4.020, 0.065, 0.100, 0.007, PUPIL, 20))
    glint = dot("Glint", 0.181 - 0.018, 4.070, 0.017, 0.022, 0.011, WHITE, 10)
    parts.append(mirrored(glint))
    bpy.data.objects.remove(glint)
    parts.append(dot("Glint", 0.181 + 0.004, 4.070, 0.017, 0.022, 0.011, WHITE, 10))

    # worried eyebrows, higher in the middle, and a wavy mouth
    pts = [on(skull_f, x, z) + np.array([0, -0.012, 0]) for x, z in ((0.148, 4.478), (0.168, 4.435), (0.225, 4.398), (0.295, 4.376), (0.352, 4.364))]
    both(tube("Brow", pts, [0.030, 0.042, 0.043, 0.036, 0.024], (0, 1, 0.2), 10, per=2, mat=BROW, flat=0.75))
    wave = [(-0.140, 3.512), (-0.112, 3.543), (-0.076, 3.556), (-0.038, 3.540), (0, 3.520), (0.038, 3.540), (0.076, 3.556), (0.112, 3.543), (0.140, 3.512)]
    pts = [on(skull_f, x, z) + np.array([0, -0.002, 0]) for x, z in wave]
    parts.append(tube("Mouth", pts, [0.0145] * 9, (0, 1, 0), 6, per=2, mat=MOUTH))

    # ------------------------------------------------------------ glasses

    a, tilt = math.radians(26), math.radians(3)
    g_u = Vector((math.cos(a), math.sin(a), 0))
    g_v = Vector((0, math.sin(tilt), math.cos(tilt)))
    g_v = (g_v - g_u * g_v.dot(g_u)).normalized()
    g_c = Vector((0.288, -0.582, 4.033))
    both(hoop("Rim", g_c, g_u, g_v, 0.229 / math.cos(a), 0.259, 0.031, 30, 8, FRAME))
    inner, outer = g_c - g_u * (0.229 / math.cos(a)), g_c + g_u * (0.229 / math.cos(a))
    parts.append(tube("Bridge", [(-inner.x + 0.004, inner.y + 0.004, 4.040), (0, inner.y - 0.012, 4.044), (inner.x - 0.004, inner.y + 0.004, 4.040)],
                      [0.036] * 3, (0, 1, 0), 10, per=2, mat=FRAME, flat=0.8))
    both(tube("Arm", [outer + Vector((-0.010, 0.0, 0.028)), outer + Vector((0.048, 0.030, 0.030)), (0.638, outer.y + 0.140, 4.064), (0.670, -0.080, 4.063),
                      (0.692, 0.085, 4.058), (0.690, 0.185, 4.045)], [0.036, 0.040, 0.037, 0.035, 0.035, 0.033], (0, 0, 1), 8, per=2, mat=FRAME))

    # ------------------------------------------------------------ the waistcoat: rings round her, from a pointed hem to the shoulders

    cols = list(zip(*VEST_ROWS))
    v_w, v_f, v_b = (pchip(cols[0], c) for c in cols[1:])
    boxy = pchip([1.80, 2.35, 2.75, 3.20], [2.35, 2.40, 3.30, 3.30])
    boxy_back = pchip([1.80, 2.30, 2.62, 3.03, 3.20], [2.35, 2.55, 6.00, 6.00, 3.60])

    def hem(x, back):
        """The lower edge: a notch in the middle of the front and a point on each side of it."""
        if back:
            return 1.985 - 0.03 * (1 - min(abs(x) / 0.5, 1) ** 2)
        return float(np.interp(abs(x), [0, 0.012, 0.150, 0.175, 0.510], [1.998, 1.990, 1.890, 1.888, 1.985]))

    def vest_at(ang, z, k=1.0):
        w, f, b, q = float(v_w(z)) * k, float(v_f(z)), float(v_b(z)), float((boxy_back if abs(ang) > 90 else boxy)(z))
        c, h = (f + b) / 2, (b - f) / 2 * k
        s, co = math.sin(math.radians(ang)), math.cos(math.radians(ang))
        return Vector((w * math.copysign(abs(s) ** (2 / q), s), c - h * math.copysign(abs(co) ** (2 / q), co), z))

    half = [0, 5, 9.5, 13.6, 18.5, 25, 33, 42, 52, 63, 76, 90, 104, 118, 132, 146, 159, 170]
    angs = half + [180] + [-v for v in half[:0:-1]]
    flat_z = [2.10, 2.20, 2.31, 2.42, 2.53, 2.64, 2.75, 2.86, 2.95, 3.02, 3.062, 3.100, 3.134, 3.163]
    base = [vest_at(v, hem(vest_at(v, 1.98).x, abs(v) > 90)) for v in angs]
    rows = []
    for k, up in ((0.90, 0.100), (0.945, 0.012), (0.975, -0.004)):       # the hem turns under
        rows.append([Vector((p.x * k, (p.y + 0.04) * k - 0.04, p.z + up)) for p in base])
    rows.append([p + Vector((0, 0, 0.014)) for p in base])
    rows += [[vest_at(v, z) for v in angs] for z in flat_z]
    parts.append(ds.loft("Vest", rows, [VEST] * (len(rows) - 1), start=None, end=(0, 0, 3.178)))

    def vest_fn(P):
        z = np.clip(P[:, 2], 1.90, 3.18)
        w, f, b = v_w(z), v_f(z), v_b(z)
        x, y = P[:, 0], P[:, 1] - (f + b) / 2
        q = np.where(y > 0, boxy_back(z), boxy(z))
        r = np.maximum((np.abs(x / w) ** q + np.abs(y * 2 / (b - f)) ** q) ** (1 / q), 1e-3)
        return np.maximum(np.maximum(np.hypot(x, y), 1e-3) * (1 - 1 / r), P[:, 2] - 3.18)

    vest_f = Field(vest_fn, *nowhere)

    def chest(x, z, lift):
        """A point on her front, lifted off the waistcoat, and the way out of it."""
        q = on(vest_f, x, z)
        e = np.eye(3) * 2e-3
        n = Vector(vest_f(q + e) - vest_f(q - e)).normalized()
        return Vector(q) + n * lift, n

    for i, z in enumerate((2.430, 2.156)):
        c, n = chest(0, z, 0.0)
        up = Vector((1, 0, 0)).cross(n).normalized()
        prof = [(0.056, -0.02), (0.064, 0.010), (0.065, 0.026), (0.056, 0.042), (0.036, 0.053), (0.017, 0.057)]
        parts.append(ds.loft(f"Button{i}", [ds.ellipse_ring(c + n * h, (1, 0, 0), up, r, r, 18) for r, h in prof], [GOLD] * 5, start=None, end=c + n * 0.058))

    # the badge, on her left
    c, n = chest(0.232, 2.668, 0.0)
    u = Vector((0, 0, 1)).cross(n).normalized()
    u = u if u.x > 0 else -u
    v = n.cross(u)
    v = v if v.z > 0 else -v
    rows = []
    for grow, h in ((0.0, -0.030), (0.0, 0.018), (-0.005, 0.026), (-0.013, 0.030)):
        ring = []
        for cx, cy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
            for t in (0, 30, 60, 90):
                r = 0.030 + grow
                ring.append(c + n * h + u * (cx * 0.072 + r * math.cos(math.radians(a0 + t))) + v * (cy * 0.029 + r * math.sin(math.radians(a0 + t))))
        rows.append(ring)
    parts.append(ds.loft("Badge", rows, [GOLD] * 3, start=None, end=c + n * 0.030))

    # ------------------------------------------------------------ shirt collar and bow tie

    tops = [(0.006, -0.262, 3.098), (0.076, -0.212, 3.178), (0.136, -0.148, 3.245), (0.172, -0.050, 3.275), (0.156, 0.040, 3.290), (0.088, 0.104, 3.297), (0.0, 0.124, 3.298)]
    lows = [(0.135, -0.352, 2.965), (0.222, -0.314, 3.012), (0.272, -0.236, 3.080), (0.284, -0.065, 3.165), (0.256, 0.088, 3.180), (0.160, 0.186, 3.172), (0.0, 0.216, 3.160)]
    flap = []
    for t, b in zip(ds.spline(tops, 3), ds.spline(lows, 3)):
        outward = Vector((t.x + b.x, t.y + b.y + 0.08, 0.30)).normalized()
        m = (t + b) / 2 + outward * 0.014
        flap.append([t - outward * 0.030, t + outward * 0.012, m + outward * 0.014, b + outward * 0.022, b + outward * 0.004 - Vector((0, 0, 0.012)), b - outward * 0.050])
    both(ds.loft("Collar", flap, [SHIRT] * (len(flap) - 1), end=None))

    rows = []
    for x, h, d, z in ((0.020, 0.048, 0.044, 3.040), (0.052, 0.056, 0.046, 3.038), (0.078, 0.080, 0.056, 3.034), (0.110, 0.108, 0.066, 3.030),
                       (0.145, 0.126, 0.072, 3.027), (0.180, 0.133, 0.072, 3.025), (0.207, 0.127, 0.064, 3.024), (0.226, 0.106, 0.050, 3.023), (0.236, 0.070, 0.030, 3.022)):
        c = Vector((x, -0.372 + 0.34 * x * x, z))
        ring = []
        for i in range(18):
            t = 2 * math.pi * i / 18
            ca, sa = math.cos(t), math.sin(t)
            ring.append(c + Vector((0, -d * math.copysign(abs(ca) ** 0.9, ca), h * math.copysign(abs(sa) ** 0.8, sa))))
        rows.append(ring)
    both(ds.loft("Bow", rows, [BOW] * 8, start=None, end=(0.239, -0.352, 3.022)))
    knot_f = Field(sm.Box((0, -0.382, 3.040), (0.056, 0.062, 0.076), rr=0.040, axis=(0, 0.10, 1)), (-0.12, -0.50, 2.92), (0.12, -0.26, 3.16))
    parts.append(quads("Knot", knot_f, 110, BOW, h=0.011, tries=2))

    # ------------------------------------------------------------ sleeves and hands

    s0, arm_v = np.array(SHOULDER), np.array(ARM)

    def along(d, r, ry, y=0.0, segs=20):
        return ds.ellipse_ring(s0 + arm_v * d + np.array((0, y, 0)), (0.80, 0, 0.60), (0, 1, 0), r, ry, segs)

    def hole(x, y, z, r, ry):
        return ds.ellipse_ring((x, y, z), (0, 0, 1), (0, 1, 0), r, ry, 20)

    tube_ = [(0.300, 0.158, 0.187), (0.440, 0.156, 0.184), (0.520, 0.155, 0.182), (0.660, 0.153, 0.180), (0.810, 0.152, 0.180)]
    hem_ = [(0.930, 0.153, 0.181), (0.962, 0.151, 0.179), (0.970, 0.142, 0.170), (0.900, 0.120, 0.148)]
    slide = lambda d: 0.022 * min(max(d / 0.9, 0), 1)                      # the arm drifts back a little on its way down
    rows = [hole(0.270, 0.045, 2.800, 0.170, 0.120), hole(0.325, 0.055, 2.805, 0.232, 0.160), hole(0.360, 0.062, 2.812, 0.254, 0.180),
            hole(0.388, 0.069, 2.815, 0.262, 0.191), ds.ellipse_ring(s0 + arm_v * 0.16, (0.447, 0, 0.894), (0, 1, 0), 0.187, 0.190, 20)]
    rows += [along(*r, slide(r[0])) for r in tube_ + hem_]
    both(ds.loft("Sleeve", rows, [SHIRT] * (len(rows) - 1), start=(0.250, 0.045, 2.800), end=None))

    wrist = s0 + arm_v * 0.98 + np.array((0, 0.022, 0))
    limb = [(sm.Cone(s0 + arm_v * 0.84 + np.array((0, 0.020, 0)), wrist, 0.124, 0.132, flat=1.18), 0.0),
            (sm.Cone(wrist + arm_v * 0.03, (1.160, 0.100, 1.850), 0.134, 0.172, flat=1.32), 0.05),
            (sm.Ellipsoid((1.222, 0.108, 1.775), (0.170, 0.248, 0.215), axis=(0.42, 0, -0.91), side=(0.91, 0, 0.42)), 0.06)]
    fingers = [((1.205, -0.052, 1.700), (1.216, -0.062, 1.428), 0.088, 0.084), ((1.285, 0.118, 1.690), (1.292, 0.124, 1.412), 0.088, 0.084),
               ((1.345, 0.280, 1.700), (1.380, 0.298, 1.488), 0.083, 0.079)]
    thumb = [sm.Cone((1.055, -0.020, 1.870), (0.972, -0.128, 1.735), 0.108, 0.092), sm.Cone((0.972, -0.128, 1.735), (0.955, -0.164, 1.606), 0.092, 0.084)]

    def hand_fn(P):
        d = None
        for shape, k in limb:
            d = shape(P) if d is None else smin(d, shape(P), max(k, 1e-3))
        f = np.full(len(P), 10.0)
        for p, q, ra, rb in fingers:
            f = smin(f, sm.Cone(p, q, ra, rb)(P), 0.004)
        return smin(smin(d, f, 0.028), smin(thumb[0](P), thumb[1](P), 0.03), 0.040)

    hand = quads("Hand", Field(hand_fn, (0.78, -0.32, 1.32), (1.54, 0.46, 2.22), sym=False), 900, SKIN, h=0.014, tries=5)
    cull(hand, (Field(lambda P: (P - s0) @ arm_v - 0.905, *nowhere, sym=False), 0.0))
    both(hand)

    # ------------------------------------------------------------ skirt, legs and shoes

    skirt_rows = [(0.950, 0.640, -0.520, 0.555), (0.956, 0.682, -0.556, 0.592), (0.975, 0.706, -0.577, 0.611), (1.010, 0.717, -0.584, 0.618),
                  (1.060, 0.715, -0.581, 0.614), (1.200, 0.688, -0.560, 0.584), (1.350, 0.656, -0.537, 0.545), (1.500, 0.624, -0.512, 0.510),
                  (1.650, 0.590, -0.487, 0.474), (1.800, 0.553, -0.461, 0.435), (1.920, 0.515, -0.438, 0.398), (2.020, 0.470, -0.412, 0.350), (2.120, 0.420, -0.370, 0.300)]

    def skirt_ring(z, w, f, b, segs=40, p=2.12):
        ring = []
        for i in range(segs):
            t = 2 * math.pi * i / segs
            s, c_ = math.sin(t), math.cos(t)
            ring.append(Vector((w * math.copysign(abs(s) ** (2 / p), s), (f + b) / 2 - (b - f) / 2 * math.copysign(abs(c_) ** (2 / p), c_), z)))
        return ring

    under = [(1.300, 0.560, -0.440, 0.470), (0.985, 0.615, -0.497, 0.532)]             # up inside, so nobody sees through her from below
    rows = [skirt_ring(*r) for r in under + skirt_rows]
    parts.append(ds.loft("Skirt", rows, [SKIRT] * (len(rows) - 1), start=(0, 0.015, 1.330), end=None))

    leg_c = lambda z: np.interp(z, [0.3, 0.5, 0.9, 1.35], [0.304, 0.300, 0.268, 0.250])
    leg = stack([(0.200, 0.306, 0.172, -0.090, 0.272), (0.360, 0.304, 0.174, -0.082, 0.282), (0.500, 0.300, 0.173, -0.076, 0.276), (0.700, 0.284, 0.171, -0.070, 0.262),
                 (0.900, 0.268, 0.170, -0.070, 0.252), (1.200, 0.255, 0.172, -0.075, 0.250), (1.340, 0.250, 0.172, -0.075, 0.250)], p=2.1, k=0.03)
    yaw = math.radians(22)
    toe, side = np.array((math.sin(yaw), -math.cos(yaw), 0)), np.array((math.cos(yaw), math.sin(yaw), 0))
    centre, half_l, half_w = np.array((0.400, -0.095, 0.0)), 0.490, 0.262
    instep = sm.Cone((0.318, 0.050, 0.225), centre + toe * 0.140 + np.array((0, 0, 0.126)), 0.196, 0.212, flat=0.76, side=side)
    foot_f = Field(lambda P: smax(smin(leg(P), instep(P), 0.085), 0.050 - P[:, 2], 0.02), (0.02, -0.52, 0.02), (0.74, 0.40, 1.36), sym=False)
    foot = quads("Leg", foot_f, 440, SKIN, h=0.018)
    rim = pchip([-1.1, -0.95, -0.60, -0.15, 0.15, 0.45, 0.60], [0.300, 0.296, 0.268, 0.238, 0.246, 0.300, 0.400])

    def shoe_fn(P):
        q = P - centre
        l, w, z = q @ toe / half_l, q @ side / half_w, P[:, 2] - 0.085
        up_, down = np.maximum(z, 0) / np.interp(l, [-0.6, 0.2], [0.250, 0.206]), np.maximum(-z, 0) / 0.25
        r = np.maximum((np.abs(l) ** np.interp(l, [-0.5, 0.1], [3.4, 2.05]) + np.abs(w) ** np.interp(l, [0.0, 0.7], [2.4, 2.05]) + up_ ** 2.2 + down ** 2.4) ** (1 / 2.35), 1e-3)
        rad = np.maximum(np.linalg.norm(np.stack([l * half_l, w * half_w, z]), axis=0), 1e-3)
        return smax(smax(rad * (1 - 1 / r), -P[:, 2], 0.040), P[:, 2] - rim(l), 0.030)

    shoe_f = Field(shoe_fn, (0.02, -0.66, -0.05), (0.78, 0.48, 0.42), sym=False)
    shoe = quads("Shoe", shoe_f, 560, SHOE, h=0.014)

    # ------------------------------------------------------------ hide what is buried, then one mesh

    print("[make] rim clear of the skin:", round(float(min(skull_f(sm._get_co(next(o for o in parts if o.name == "Rim"))))), 3))
    cull(head, (sweep_f, 0.05), (lobe_f, 0.05), (Field(lambda P: P[:, 2] - 3.02, *nowhere), 0.0))
    cull(sweep, (skull_f, 0.10), (lobe_f, 0.09), (bun_f, 0.06))
    cull(lobe, (skull_f, 0.07), (sweep_f, 0.07))
    cull(bun, (sweep_f, 0.03))
    for o in parts:
        if o.name.startswith("Ear"):
            cull(o, (sweep_f, 0.03))
    cull(foot, (shoe_f, 0.02), (Field(lambda P: 1.29 - P[:, 2], *nowhere), 0.0))
    cull(shoe, (foot_f, 0.025))
    parts.extend((head, sweep, lobe, bun))
    both(foot)
    both(shoe)

    for o in parts:
        print(f"[make] {o.name}: {ds.tris(o)} triangles")
    mats = materials(ds)
    for o in parts:                              # joining keeps each face's slot only if every part has the slots
        ds.set_materials(o, mats)
    her = ds.join(parts, "Teller")
    ds.smooth(her, 50)

    def detail(face):
        """Texture space by what players look at: the face most, the soles least."""
        c_, m = face.center, face.material_index
        if m == SKIN and c_.z > 3.2 and c_.y < 0.1:
            return 1.8
        if m == SKIN and 1.4 < c_.z < 2.1 and abs(c_.x) < 1.06 and c_.y < 0.02:
            return 0.95                          # the thumb: a patch of its own, or it lands on the fingers in the texture
        if m == VEST and abs(c_.x) < 0.24 and c_.y < 0 and c_.z > 2.0:
            return 1.9                           # the painted shirt front, for a clean edge
        if m in (WHITE, PUPIL, MOUTH, GOLD, NOSE, BROW, BOW):
            return 1.4
        if c_.z < 0.03 and face.normal.z < -0.8 or m == SKIRT and face.normal.z < -0.5:
            return 0.25
        return 0.9

    ds.unwrap_weighted(her, detail, size=TEX_SIZE)
    return her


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

    # painted on the waistcoat: the shirt in its neckline, and the edge where it buttons
    vest = ds.Graph("Vest")
    side, front = vest.math("ABSOLUTE", vest.x), vest.math("LESS_THAN", vest.y, -0.10)
    low = vest.maprange(vest.z, 2.625, 2.900, 0.0, 0.158, clamp=False)
    high = vest.maprange(vest.z, 2.900, 3.150, 0.158, 0.300, clamp=False)
    edge = vest.mixf(low, high, vest.math("GREATER_THAN", vest.z, 2.900))
    shirt = vest.math("MULTIPLY", front, vest.maprange(vest.math("SUBTRACT", edge, side), -0.003, 0.003))
    lap = vest.mixf(vest.maprange(vest.z, 2.625, 2.500, 0.0, 0.052), 0.0, vest.maprange(vest.z, 2.130, 1.995))
    seam = vest.maprange(vest.math("ABSOLUTE", vest.math("SUBTRACT", vest.x, lap)), 0.009, 0.004)
    seam = vest.math("MULTIPLY", vest.math("MULTIPLY", seam, front), vest.math("LESS_THAN", vest.z, 2.620))
    cloth = vest.mix("#103f29", "#0b2a1b", seam)
    shaded(vest, vest.mix(cloth, "#f8f4f1", shirt), 0.85, "#8a9a92")

    skin = ds.Graph("Skin")
    bowl = [skin.maprange(v, c - r, c + r, -1.0, 1.0, clamp=False) for v, c, r in ((skin.math("ABSOLUTE", skin.x), 0.735, 0.110), (skin.y, 0.220, 0.112), (skin.z, 3.878, 0.158))]
    far = skin.math("ADD", skin.math("ADD", *(skin.math("MULTIPLY", v, v) for v in bowl[:2])), skin.math("MULTIPLY", bowl[2], bowl[2]))
    shaded(skin, skin.mix("#ffc695", "#f0a878", skin.maprange(far, 1.05, 0.35)), 0.85, "#f2b896", 0.09)

    return [skin.mat, flat("Nose", "#ff9e74", 0.80, "#f09a78", 0.11), flat("White", "#fdf9f6", 0.35, "#dccfcb", 0.08),
            flat("Pupil", "#1c1412", 0.35, "#ffffff", 0.02), flat("Mouth", "#a23f1f", 0.85, "#ffffff", 0.02), flat("Hair", "#82371f", 0.80, "#8c5a4c", 0.20),
            flat("Frame", "#2a2321", 0.60, "#ffffff", 0.02), vest.mat, flat("Shirt", "#f8f4f1", 0.85, "#cfc4c2"), flat("Skirt", "#3c3835", 0.85, "#8c8684"),
            flat("Shoe", "#231a17", 0.55, "#8a8a90"), flat("Gold", "#efb034", 0.35, "#c98a34"), flat("Bow", "#184330", 0.80, "#6f8a7c", 0.10),
            flat("Brow", "#70301f", 0.80, "#ffffff", 0.02)]
