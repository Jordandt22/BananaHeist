"""The short, round bank guard: 4.8 studs to the top of the cap, facing -Y, in the reference's A-pose.

    py -3 Art/kit/make.py GuardRound [--bake]

Measured from Vault/Reference Images/characters/guard_round.png (front and side view, 136 pixels a stud). Built like the
tall guard: soft shapes are distance fields turned into even quads (kit/human.py), hard ones are lofts. Everything is
one mesh, mirrored exactly left to right, except the glint in the eyes.
"""
import math
import os

TEX_SIZE = 1024
PREVIEW_RES = (820, 1000)

(SKIN, SHIRT, COLLAR, TROUSERS, CAP, BLACK, SHOE, HAIR, NOSE, LID, WHITE, PUPIL, GOLD, BUCKLE, LINE, SMILE) = range(16)

ARM = (0.616, 0.0, -0.788)                       # 38 degrees out from straight down
SHOULDER = (0.76, 0.40, 2.74)
WRIST = (1.435, 0.435, 1.875)
BELT = (1.485, 0.055)                            # the belt's middle height at y = 0, and how much it rises to the back
FACE_BOX = (-0.75, 3.05, 0.75, 3.85)             # the painted part of the face: x0, z0, x1, z1


# ---------------------------------------------------------------- the R15 rig (kit/rig15.py), in the A-pose above

ELBOW = tuple(s + a * 0.60 for s, a in zip(SHOULDER, ARM))
RIG = {
    "joints": {"LowerTorso": (0, 0.0, 1.42), "UpperTorso": (0, 0.0, 1.62), "Head": (0, 0.12, 2.98),
               "UpperArm": SHOULDER, "LowerArm": ELBOW, "Hand": WRIST,
               "UpperLeg": (0.433, 0.06, 1.08), "LowerLeg": (0.433, 0.08, 0.68), "Foot": (0.450, 0.10, 0.36)},
    "arm_turn": 3,                               # leaves them 35 degrees out: any lower and they sink into the belly
    "points": {"HatAttachment": ("Head", (0, 0.20, 4.76)), "GripAttachment": ("Hand", (1.64, 0.47, 1.45)),
               "ShoulderAttachment": ("UpperArm", (0.86, 0.40, 2.86))},
    "root": {"size": [2.0, 2.0, 1.0], "centre": [0, 2.21, 0]},              # Roblox studs, HumanoidRootPart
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

        if (lo[2] + hi[2]) / 2 > 3.25:
            kind = "head"                        # he has no neck: the whole head turns in the collar
            put(Head=1)
        elif hi[2] < 0.60:
            kind = "shoe"
            put(Foot=1)
        elif lo[0] > 0.55 and lo[2] < 1.60:
            kind = "arm"
            fore, hand = ramp(along[v], 0.48, 0.74), ramp(along[v], 1.02, 1.22)
            put(UpperArm=1 - fore, LowerArm=fore * (1 - hand), Hand=hand)
        elif lo[0] > 0.55:
            kind = "sleeve"
            put(UpperArm=1)
        elif lo[2] > 1.15 and hi[2] < 1.80:
            kind = "belt"
            put(LowerTorso=1)
        elif hi[2] < 1.80:
            kind = "trousers"
            # the leg is what stands under it; the belly hanging in front stays with the body
            far = np.hypot((p[:, 0] - 0.433) / 0.41, (p[:, 1] - 0.08) / 0.50)
            leg = (1 - ramp(p[:, 2], 0.90, 1.24)) * (1 - ramp(far, 1.02, 1.35))
            shin = 1 - ramp(p[:, 2], 0.54, 0.82)
            put(LowerTorso=1 - leg, UpperLeg=leg * (1 - shin), LowerLeg=leg * shin)
        elif lo[2] > 2.40:
            kind = "collar"
            put(UpperTorso=1)
        else:
            kind = "shirt"
            put(UpperTorso=1)
            low = 1 - ramp(p[:, 2], 1.64, 2.00)  # tucked into the belt
            low *= 0.95                          # never all of it: every face must belong to a part of the shirt
            W[v] *= (1 - low)[:, None]
            W[v, ix["LowerTorso"]] += low
        found[kind] = found.get(kind, 0) + 1
    print("[rig15] pieces:", found)
    return names, W, own


# ---------------------------------------------------------------- the painted blush

def decals(out):
    import numpy as np
    from PIL import Image

    px, ss = 700, 2                              # pixels a stud, drawn twice as big and shrunk
    x0, z0, x1, z1 = FACE_BOX
    w, h = round((x1 - x0) * px * ss), round((z1 - z0) * px * ss)
    X, Z = np.meshgrid(x0 + (np.arange(w) + 0.5) / (px * ss), z1 - (np.arange(h) + 0.5) / (px * ss))
    X = np.abs(X)

    blush = 0.62 * np.exp(-((((X - 0.455) / 0.135) ** 2 + ((Z - 3.535) / 0.090) ** 2) ** 1.4))

    rgb = np.zeros(X.shape + (3,)) + np.array([253, 193, 140.0])
    alpha = np.zeros(X.shape)
    for mask, color in ((blush, (255, 146, 112)),):
        both = mask + alpha * (1 - mask)
        k = np.where(both > 0, mask / np.maximum(both, 1e-6), 0)[..., None]
        rgb, alpha = rgb * (1 - k) + np.array(color, float) * k, both
    img = np.concatenate([rgb, alpha[..., None] * 255], -1).round().astype(np.uint8)
    Image.fromarray(img, "RGBA").resize((w // ss, h // ss), Image.LANCZOS).save(os.path.join(out, "paint_face.png"))


def build(out_dir):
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

    # ------------------------------------------------------------ head and ears

    face = stack([(2.860, 0, 0.170, -0.310, 0.200), (2.890, 0, 0.275, -0.405, 0.320), (2.960, 0, 0.410, -0.525, 0.450),
                   (3.050, 0, 0.510, -0.617, 0.550), (3.150, 0, 0.580, -0.655, 0.620), (3.250, 0, 0.622, -0.660, 0.680),
                   (3.350, 0, 0.640, -0.605, 0.720), (3.450, 0, 0.630, -0.540, 0.745), (3.550, 0, 0.605, -0.480, 0.755),
                   (3.650, 0, 0.572, -0.445, 0.757), (3.750, 0, 0.530, -0.410, 0.757), (3.850, 0, 0.485, -0.380, 0.750),
                   (3.950, 0, 0.445, -0.342, 0.735), (4.050, 0, 0.410, -0.290, 0.700), (4.200, 0, 0.375, -0.180, 0.620),
                   (4.320, 0, 0.330, -0.100, 0.520)], p=2.2)
    muzzle = sm.Ellipsoid((0, -0.420, 3.335), (0.370, 0.225, 0.165))
    skull = lambda P: smin(face(P), muzzle(P), 0.12)
    skull_f = Field(skull, (-0.75, -0.75, 2.78), (0.75, 0.85, 4.40))
    head = quads("Head", skull_f, 760, SKIN, h=0.026)

    def on_face(x, z):
        """Where the head is, straight behind a point of the front view."""
        ys = np.linspace(-0.9, 0.3, 2401)
        inside = skull_f(np.stack([np.full(2401, x), ys, np.full(2401, z)], 1)) < 0
        return np.array([x, ys[np.argmax(inside)], z])

    ear = sm.Ellipsoid((0.622, 0.335, 3.550), (0.138, 0.176, 0.206), axis=(0.10, 0.06, 1), side=(1, -0.30, 0))
    dish = sm.Ellipsoid((0.768, 0.300, 3.568), (0.075, 0.115, 0.135), axis=(0.10, 0.06, 1), side=(1, -0.30, 0))
    ear_f = Field(lambda P: smax(ear(P), -dish(P), 0.060), (0.42, 0.10, 3.28), (0.84, 0.58, 3.82), sym=False)
    both(cull(quads("Ear", ear_f, 200, SKIN, h=0.016, tries=2), (skull_f, 0.03)))

    # ------------------------------------------------------------ hair: thick at the temples, down to the collar behind

    locks = stack([(3.080, 0, 0.480, -0.300, 0.590), (3.200, 0, 0.550, -0.300, 0.685), (3.300, 0, 0.575, -0.300, 0.745),
                   (3.450, 0, 0.587, -0.300, 0.793), (3.650, 0, 0.587, -0.300, 0.803), (3.800, 0, 0.585, -0.300, 0.792),
                   (3.900, 0, 0.572, -0.300, 0.775), (3.990, 0, 0.532, -0.300, 0.740), (4.100, 0, 0.480, -0.300, 0.700), (4.200, 0, 0.430, -0.300, 0.640),
                   (4.300, 0, 0.390, -0.300, 0.580)], p=2.2)

    def hair_fn(P):
        y, z = P[:, 1], P[:, 2]
        line = 0.058 + 0.040 * np.exp(-((z - 3.795) / 0.045) ** 2) + 0.022 / (1 + np.exp((z - 3.76) / 0.015))   # the hairline
        hem = np.minimum(3.655, np.maximum(3.150, 3.150 + 1.35 * (0.60 - y))      # the sideburn, then down behind the ear
                         + 1.2 * np.maximum(np.abs(P[:, 0]) - 0.28, 0) ** 1.6)
        d = smin(locks(P), skull(P) - 0.048, 0.03)
        return smax(smax(d, line - y, 0.040), hem - z, 0.030)

    hair_f = Field(hair_fn, (-0.70, -0.02, 3.05), (0.70, 0.90, 4.36))
    hair = quads("Hair", hair_f, 820, HAIR, h=0.018)

    # ------------------------------------------------------------ face

    nose = sm.Ellipsoid((0, -0.600, 3.580), (0.190, 0.182, 0.150))
    parts.append(cull(hu.ellipsoid_mesh(ds, "Nose", nose.c, nose.r, 18, 9, NOSE, axis="y"), (skull_f, 0.02)))

    # the eyes are shallow lenses that lean with the face; e_x, e_f, e_u: across, forward and up
    out, lean = math.radians(18), math.radians(17)
    e_x = Vector((math.cos(out), math.sin(out), 0))
    e_f = Vector((math.sin(out) * math.cos(lean), -math.cos(out) * math.cos(lean), math.sin(lean)))
    e_u = e_f.cross(e_x)
    eye_r = (0.141, 0.072, 0.172)
    eye_c = Vector(on_face(0.208, 3.780)) + e_f * 0.002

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

    # the eyelid: a cap of a slightly bigger ball; its edge is an arc, higher in the middle, with a painted lash line
    lid_pole, lid_edge = (0.14, -0.66, 1.0), math.radians(92)
    stops = [(lid_edge, -0.004), (lid_edge, 0.013), (lid_edge - math.radians(4), 0.016)]
    stops += [(lid_edge * k, 0.018) for k in (0.80, 0.63, 0.46, 0.30, 0.15)]
    both(cull(ball("Lid", lid_pole, stops, [LINE, LINE] + [LID] * 5, 22, 0.018), (skull_f, 0.02)))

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

    both(dot("Pupil", 0.150, 3.806, 0.070, 0.007, PUPIL, 16))
    glint = dot("Glint", 0.148 - 0.028, 3.830, 0.016, 0.011, WHITE, 8)
    parts.append(mirrored(glint))
    bpy.data.objects.remove(glint)
    parts.append(dot("Glint", 0.148 + 0.028, 3.830, 0.016, 0.011, WHITE, 8))       # the same side on both, as light is

    brow_line = [(0.330, 3.962, 0.024), (0.290, 4.008, 0.037), (0.215, 4.043, 0.047), (0.140, 4.046, 0.050)]
    brow_pts = [on_face(x, z) + np.array([0, -0.010, 0]) for x, z, _ in brow_line]
    path = ds.spline(brow_pts, 3)
    rr = np.interp(np.linspace(0, 3, len(path)), range(4), [b[2] for b in brow_line])
    ends = lambda i: 0.80 if i in (0, len(path) - 1) else 1.0
    both(ds.sweep("Brow", path, lambda p: (0, -1, 0.3),
                  lambda i: [(a * 0.70 * rr[i] * ends(i), b * rr[i] * ends(i)) for a, b in ds.circle_profile(1, 8)],
                  [HAIR] * (len(path) - 1), start=path[0] + (path[0] - path[1]).normalized() * 0.016,
                  end=path[-1] + (path[-1] - path[-2]).normalized() * 0.030))

    # the smile is a thin shape, not paint: Roblox simplifies the head a few studs away, which bent a painted line to bits
    def out_of_face(p):
        e = np.eye(3) * 0.012
        return Vector(skull_f(np.array(p) + e) - skull_f(np.array(p) - e)).normalized()

    turns = np.radians(np.linspace(-177, -3, 27))
    smile = [Vector(on_face(0.298 * math.cos(t), 3.445 + 0.192 * math.sin(t))) for t in turns]
    outward = [out_of_face(q) for q in smile]
    wide = np.interp(np.abs(np.degrees(turns) + 90), [0, 45, 75, 87], [0.0150, 0.0145, 0.0115, 0.0075])
    parts.append(ds.sweep("Smile", smile, outward,
                          lambda i: [(a * 0.022 - 0.008, b * wide[i]) for a, b in ds.circle_profile(1, 6)],
                          [SMILE] * (len(smile) - 1), start=smile[0] + (smile[0] - smile[1]).normalized() * 0.008,
                          end=smile[-1] + (smile[-1] - smile[-2]).normalized() * 0.008))

    # ------------------------------------------------------------ cap: built level, tipped back 26 degrees

    tip = math.radians(26)
    up, fwd = Vector((0, math.sin(tip), math.cos(tip))), Vector((0, -math.cos(tip), math.sin(tip)))
    mid = Vector((0, 0.330, 4.165))              # the middle of the top of the band

    def cap_ring(rx, rf, h, shift=0.0, segs=36):
        """h: height over the top of the band; shift: how far the ring sits forward."""
        return [mid + Vector((rx * math.sin(2 * math.pi * i / segs), 0, 0))
                + fwd * (shift + rf * math.cos(2 * math.pi * i / segs)) + up * h for i in range(segs)]

    crown = [(0.470, 0.470, -0.010, 0.00), (0.545, 0.550, 0.035, 0.01), (0.603, 0.612, 0.105, 0.035),
             (0.633, 0.652, 0.190, 0.065), (0.630, 0.655, 0.265, 0.078), (0.607, 0.632, 0.315, 0.082),
             (0.550, 0.573, 0.363, 0.082), (0.440, 0.460, 0.400, 0.082), (0.240, 0.250, 0.425, 0.082)]
    parts.append(ds.loft("Crown", [cap_ring(rx, rf, h, s) for rx, rf, h, s in crown], [CAP] * 8, start=None,
                         end=mid + fwd * 0.082 + up * 0.432))
    band = [(0.495, 0.015), (0.528, -0.008), (0.514, -0.136), (0.496, -0.152), (0.340, -0.140)]
    parts.append(ds.loft("Band", [cap_ring(r, r, h) for r, h in band], [BLACK] * 4, start=None, end=None))

    visor = []
    for i in range(19):
        a = math.radians(-88 + 176 * i / 18)
        ca, sa = max(0.0, math.cos(a)), math.sin(a)
        at = mid + Vector((0.504 * sa, 0, 0)) + fwd * (0.504 * ca) + up * -0.118
        edge = Vector((math.copysign(0.556 * abs(sa) ** 0.95 - 0.034 * abs(sa) ** 10, sa), 0.235 - 0.845 * ca ** 1.12,
                       4.062 + 0.140 * ca * ca - 0.008 * abs(math.sin(2 * a))))
        prof = [(0.0, 0.026), (0.45, 0.034), (0.84, 0.036), (0.96, 0.022), (0.99, -0.004), (0.94, -0.030), (0.80, -0.038),
                (0.45, -0.032), (0.0, -0.024)]
        visor.append([at.lerp(edge, t) + Vector((0, -0.25, 0.97)) * (e * (0.35 + 0.65 * ca ** 0.5) + 0.030 * ca * math.sin(math.pi * t))
                      for t, e in prof])
    parts.append(ds.loft("Visor", visor, [BLACK] * 18))

    shield = [(0, 4.722), (0.045, 4.686), (0.100, 4.668), (0.150, 4.672), (0.172, 4.640), (0.170, 4.550), (0.150, 4.465),
              (0.102, 4.402), (0.048, 4.366), (0, 4.355)]
    shield = shield + [(-x, z) for x, z in shield[-2:0:-1]]
    face_y = pchip([4.32, 4.40, 4.50, 4.62, 4.74], [-0.205, -0.238, -0.258, -0.262, -0.220])

    def shield_ring(k, lift):
        return [Vector((x * k, float(face_y(4.54 + (z - 4.54) * k)) + 1.3 * (x * k) ** 2 - lift, 4.54 + (z - 4.54) * k))
                for x, z in shield]

    parts.append(ds.loft("Badge", [shield_ring(1.0, -0.13), shield_ring(1.0, 0.0), shield_ring(0.93, 0.018),
                                   shield_ring(0.55, 0.026)], [GOLD] * 3, start=None))

    # ------------------------------------------------------------ shirt: the belly and the shoulders, then the sleeves

    torso = stack([(1.420, 0, 0.950, -0.925, 0.895), (1.540, 0, 1.005, -0.990, 0.945), (1.640, 0, 1.043, -1.055, 0.977),
                   (1.750, 0, 1.060, -1.085, 1.005), (1.850, 0, 1.058, -1.087, 1.012), (1.950, 0, 1.042, -1.072, 1.006),
                   (2.050, 0, 1.012, -1.050, 0.992), (2.150, 0, 0.970, -1.013, 0.976), (2.250, 0, 0.920, -0.954, 0.948),
                   (2.350, 0, 0.862, -0.881, 0.920), (2.450, 0, 0.805, -0.793, 0.896), (2.550, 0, 0.752, -0.675, 0.866),
                   (2.650, 0, 0.705, -0.545, 0.830), (2.750, 0, 0.660, -0.450, 0.790), (2.850, 0, 0.615, -0.380, 0.742),
                   (2.950, 0, 0.560, -0.300, 0.688), (3.050, 0, 0.470, -0.180, 0.590), (3.100, 0, 0.400, -0.100, 0.520)],
                  p=2.1)
    s0, arm_v = np.array(SHOULDER), np.array(ARM)
    slope = sm.Cone((0.420, 0.300, 2.835), (0.780, 0.390, 2.635), 0.200, 0.192, flat=1.25)
    shoulder = sm.Cone(s0, s0 + arm_v * 0.05, 0.178, 0.184, flat=1.28)

    def shirt_fn(P):
        return smin(smin(torso(P), slope(P), 0.10), shoulder(P), 0.060)

    shirt_f = Field(shirt_fn, (-1.40, -1.18, 1.34), (1.40, 1.10, 3.18))
    shirt = quads("Shirt", shirt_f, 1000, SHIRT, h=0.030)

    # each sleeve is a closed piece with a round end inside the shoulder. As one cloth with the shirt it tore open when
    # he lifted the arm, because the arm hangs so close to the belly
    end = [(0.030 - 0.172 * math.sin(a), 0.172 * math.cos(a)) for a in map(math.radians, (72, 48, 24, 0))]
    tube = end + [(d, 0.176 + 0.1333 * (d - 0.05)) for d in (0.120, 0.220, 0.320, 0.400)]
    hem = [(0.425, 0.228), (0.458, 0.249), (0.512, 0.257), (0.536, 0.247), (0.532, 0.222), (0.490, 0.170)]
    both(ds.loft("Sleeve", [ds.ellipse_ring(s0 + arm_v * d, (0.788, 0, 0.616), (0, 1, 0), r, r * 1.28, 20)
                            for d, r in tube + hem], [COLLAR] * (len(tube) + len(hem) - 1),
                 start=tuple(s0 - arm_v * 0.142), end=None))

    # the collar lies on the shirt: its lower edge follows the cloth, its upper edge the neck
    top_edge = [(0.190, -0.360, 2.875), (0.330, -0.250, 2.915), (0.460, -0.050, 2.980), (0.535, 0.120, 3.055),
                (0.530, 0.280, 3.100), (0.400, 0.460, 3.125), (0.200, 0.585, 3.130), (0.0, 0.615, 3.130)]
    low_edge = [(0.165, -0.430, 2.845), (0.410, -0.380, 2.665), (0.530, -0.020, 2.810), (0.580, 0.140, 2.905),
                (0.565, 0.320, 2.985), (0.430, 0.520, 3.000), (0.220, 0.660, 2.995), (0.0, 0.695, 2.990)]

    def lay(points, field, lift):
        q = field.project(points, 6)
        eps = 1e-3
        n = np.stack([(field(q + e) - field(q - e)) / (2 * eps) for e in np.eye(3) * eps], axis=1)
        q = q + n / np.linalg.norm(n, axis=1)[:, None] * lift
        q[-1, 0] = 0.0
        return [Vector(p) for p in q]

    cut = lambda pts: ds.spline(pts[:2], 3)[:-1] + ds.spline(pts[1:], 3)     # a sharp corner at the collar's point
    tops, lows = cut(lay(top_edge, skull_f, 0.022)), cut(lay(low_edge, shirt_f, 0.012))
    flap = []
    for t, b in zip(tops, lows):
        outward = Vector((t.x + b.x, t.y + b.y - 0.20, 0.35)).normalized()
        m = (t + b) / 2 + outward * 0.030
        flap.append([t - outward * 0.020, t + outward * 0.014, m + outward * 0.010, b + outward * 0.024,
                     b + outward * 0.006 - Vector((0, 0, 0.014)), b - outward * 0.035])
    both(ds.loft("Collar", flap, [COLLAR] * (len(flap) - 1), end=None))

    # ------------------------------------------------------------ belt: slanted edges, so no thin ledge can flicker

    def belt_ring(h, hw, front, back, segs=36):
        c, hd, ring = (front + back) / 2, (back - front) / 2, []
        for i in range(segs):
            a = 2 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            r = (abs(ca) ** 2.1 + abs(sa) ** 2.1) ** (-1 / 2.1)
            y = c + r * sa * hd
            ring.append(Vector((r * ca * hw, y, BELT[0] + BELT[1] * y + h)))
        return ring

    belt = [(0.130, 1.000, -0.975, 0.945), (0.098, 1.056, -1.034, 0.996), (0.000, 1.042, -1.010, 0.982),
            (-0.098, 1.008, -0.970, 0.950), (-0.130, 0.950, -0.905, 0.885)]
    parts.append(ds.loft("Belt", [belt_ring(*r) for r in belt], [BLACK] * 4, start=None, end=None))
    parts.append(ds.block("Buckle", (0, -1.020, 1.420), (0.465, 0.090, 0.285), 0.020, mat=BUCKLE,
                          axes=((1, 0, 0), (0, 0.945, 0.327), (0, -0.327, 0.945))))

    # ------------------------------------------------------------ trousers: the bottom of the belly on two short legs

    bowl = sm.Ellipsoid((0, -0.030, 1.620), (1.030, 0.985, 0.720))
    leg = stack([(0.325, 0.432, 0.312, -0.300, 0.512), (0.450, 0.4325, 0.332, -0.318, 0.521),
                 (0.650, 0.433, 0.353, -0.360, 0.529), (0.850, 0.441, 0.378, -0.404, 0.551), (0.950, 0.443, 0.388, -0.415, 0.565),
                 (1.050, 0.443, 0.397, -0.430, 0.600), (1.250, 0.440, 0.410, -0.440, 0.640)], p=2.8, k=0.03)

    def trousers_fn(P):
        return smin(smax(bowl(P), P[:, 2] - 1.55, 0.03), leg(P), 0.024)

    trousers_f = Field(trousers_fn, (-1.15, -1.12, 0.25), (1.15, 1.08, 1.62))
    trousers = quads("Trousers", trousers_f, 900, TROUSERS, h=0.030)

    # ------------------------------------------------------------ arms: one skin from inside the sleeve to the fingers

    wrist = np.array(WRIST)
    limb = [(sm.Cone(s0 + arm_v * 0.30, wrist, 0.194, 0.222, flat=1.26), 0.0),
            (sm.Cone(wrist, (1.540, 0.455, 1.730), 0.220, 0.240, flat=1.35), 0.05),
            (sm.Ellipsoid((1.582, 0.468, 1.690), (0.232, 0.350, 0.250), axis=(0.45, 0, -0.89), side=(0.89, 0, 0.45)), 0.07)]
    fingers = [((1.585, 0.272, 1.620), (1.605, 0.270, 1.290), 0.122, 0.128),
               ((1.665, 0.507, 1.620), (1.695, 0.507, 1.262), 0.122, 0.128),
               ((1.750, 0.725, 1.620), (1.790, 0.725, 1.350), 0.112, 0.118)]
    thumb = sm.Cone((1.350, 0.180, 1.800), (1.308, 0.070, 1.505), 0.140, 0.130)

    def arm_fn(P):
        d = None
        for shape, k in limb:
            d = shape(P) if d is None else smin(d, shape(P), max(k, 1e-3))
        f = np.full(len(P), 10.0)
        for a, b, ra, rb in fingers:
            f = smin(f, sm.Cone(a, b, ra, rb)(P), 0.004)
        return smin(smin(d, f, 0.025), thumb(P), 0.050)

    arm = quads("Arm", Field(arm_fn, (0.60, -0.16, 1.02), (2.06, 1.00, 2.84), sym=False), 660, SKIN, h=0.022, tries=5)

    # ------------------------------------------------------------ shoes: short, wide and a little turned out

    turn = math.radians(25)
    toe = np.array((math.sin(turn), -math.cos(turn), 0))
    side = np.array((math.cos(turn), math.sin(turn), 0))
    centre = np.array((0.572, -0.033, 0.0))
    half_l, half_w = 0.602, 0.432

    def shoe_fn(P):
        q = P - centre
        l, w, z = q @ toe / half_l, q @ side / half_w, P[:, 2] - 0.10
        height = 0.335 + 0.020 * np.clip(l, -1, 1)
        up_, down = np.maximum(z, 0) / height, np.maximum(-z, 0) / 0.30      # a domed top on nearly upright sides
        r = np.maximum((np.abs(l) ** 2.5 + np.abs(w) ** 2.5 + up_ ** 2.15 + down ** 2.4) ** (1 / 2.3), 1e-3)
        rad = np.maximum(np.linalg.norm(np.stack([l * half_l, w * half_w, z]), axis=0), 1e-3)
        return smax(rad * (1 - 1 / r), -P[:, 2], 0.045)

    shoe_f = Field(shoe_fn, (-0.02, -0.72, -0.06), (1.16, 0.66, 0.52), sym=False)
    shoe = quads("Shoe", shoe_f, 260, SHOE, h=0.022)

    # ------------------------------------------------------------ hide what is buried, then one mesh

    cap_inside = Field(lambda P: np.maximum(np.hypot(P[:, 0], (P - np.array(mid)) @ np.array(fwd)) - 0.515,
                                            -0.120 - (P - np.array(mid)) @ np.array(up)), *nowhere)
    above_belt = lambda P: P[:, 2] - BELT[0] - BELT[1] * P[:, 1]
    cull(head, (cap_inside, 0.0), (shirt_f, 0.14), (hair_f, 0.03))
    cull(hair, (cap_inside, 0.0), (skull_f, 0.02))
    cull(shirt, (Field(above_belt, *nowhere), 0.02), (skull_f, 0.14))
    cull(trousers, (Field(lambda P: -above_belt(P) - 0.06, *nowhere), 0.0), (shoe_f, 0.03))
    # the arm ends just inside the cuff: higher up it would poke through the sleeve when he lifts it
    cull(arm, (Field(lambda P: (P - s0) @ arm_v - 0.475, *nowhere, sym=False), 0.0))
    cull(shoe, (Field(leg, *nowhere), 0.04))
    parts.extend((head, hair, shirt, trousers))
    both(arm)
    both(shoe)

    # how far the hanging arm stays from the belly, by how far it is turned in from the A-pose
    co = sm._get_co(arm) - s0
    co = co[co @ arm_v > 0.60]
    for t in range(0, 30, 4):
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
        q = np.stack([co[:, 0] * c + co[:, 2] * s, co[:, 1], co[:, 2] * c - co[:, 0] * s], 1) + s0
        print(f"[make] arm {38 - t} degrees out: {min(Field(torso, *nowhere)(q).min(), trousers_f(q).min()):.3f} studs clear")

    for o in parts:
        print(f"[make] {o.name}: {ds.tris(o)} triangles")
    mats = materials(ds, out_dir)
    for o in parts:                              # joining keeps each face's slot only if every part has the slots
        ds.set_materials(o, mats)
    guard = ds.join(parts, "GuardRound")
    ds.smooth(guard, 50)

    FACE = 2.4

    def detail(face):
        """Texture space by what players look at: the face most, the soles least."""
        c, m = face.center, face.material_index
        if m == SKIN and c.z > 2.85 and c.y < 0.1:
            # the front is a group of its own, so it is laid out straight on: in one group with the cheeks it was
            # squeezed to a third of its height
            return FACE if face.normal.y < -0.5 and abs(c.x) < 0.68 else 1.6
        if m == SHIRT and abs(c.x) < 0.36 and c.z > 2.62 and c.y < -0.10:
            return 2.0                           # the painted V of the neck, for a clean edge
        if m in (WHITE, PUPIL, LID, LINE, SMILE, GOLD, NOSE):
            return 1.4
        if c.z < 0.06 and face.normal.z < -0.8:
            return 0.25
        return 0.9

    ds.unwrap_weighted(guard, detail, size=TEX_SIZE)

    return guard


def materials(ds, out_dir):
    """Flat colours (the tall guard's) with a soft painted shadow where shapes meet, in slot order."""
    def shaded(g, color, rough, shade, reach=0.16, keep=None):
        # skin buried inside another shape sees no light at all: it stays bright, or its dark texels bleed out along
        # the line where the two shapes meet
        ao = g.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 16
        ao.inputs["Distance"].default_value = reach
        dark = g.ramp(ao.outputs["AO"], [(0.0, "#ffffff"), (0.04, "#ffffff"), (0.14, shade), (1.0, "#ffffff")])
        if keep is not None:
            dark = g.mix("#ffffff", dark, keep)
        return g.finish(g.mix(color, dark, 1.0, "MULTIPLY"), rough)

    def flat(name, color, rough, shade, reach=0.16):
        g = ds.Graph(name)
        return shaded(g, color, rough, shade, reach)

    skin = ds.Graph("Skin")
    x0, z0, x1, z1 = FACE_BOX
    paint, alpha = skin.decal(os.path.join(out_dir, "paint_face.png"), skin.maprange(skin.x, x0, x1, clamp=False),
                              skin.maprange(skin.z, z0, z1, clamp=False))
    tone = skin.mix("#fdc18c", paint, skin.math("MULTIPLY", alpha, skin.math("LESS_THAN", skin.y, -0.02)))
    # the hollow of the ear
    far = skin.math("SQRT", skin.math("ADD", skin.math("POWER", skin.math("ABSOLUTE", skin.maprange(
        skin.y, 0.318, 0.418, clamp=False)), 2.0), skin.math("POWER", skin.math("ABSOLUTE", skin.maprange(
            skin.z, 3.572, 3.692, clamp=False)), 2.0)))
    hollow = skin.math("MULTIPLY", skin.maprange(far, 1.0, 0.25), skin.maprange(skin.math("ABSOLUTE", skin.x), 0.64, 0.66))
    tone = skin.mix(tone, "#f0a066", skin.math("MULTIPLY", hollow, 0.70))
    shaded(skin, tone, 0.85, "#d98a5e")

    # the open neck of the shirt is painted: skin in a V between the collar's points
    shirt = ds.Graph("Shirt")
    vee = skin_v = shirt.math("SUBTRACT", shirt.z, shirt.math("ADD", 2.735, shirt.math(
        "MULTIPLY", shirt.math("ABSOLUTE", shirt.x), 0.71)))
    skin_v = shirt.math("MULTIPLY", shirt.maprange(vee, -0.003, 0.003), shirt.math("LESS_THAN", shirt.y, -0.10))
    # hardly any crease beside the arm: it would stay behind as a smudge when he lifts it. The sleeve keeps its own
    beside = shirt.math("MULTIPLY", shirt.maprange(shirt.math("ABSOLUTE", shirt.x), 0.52, 0.66),
                        shirt.maprange(shirt.z, 1.80, 1.95))
    keep = shirt.math("SUBTRACT", 1.0, shirt.math("MULTIPLY", beside, 0.85))
    shaded(shirt, shirt.mix("#2a3b7a", "#f0ae78", skin_v), 0.85, "#7f86b4", keep=keep)

    # the shoe's sole: a thin dark line above it
    shoe = ds.Graph("Shoe")
    welt = shoe.maprange(shoe.math("ABSOLUTE", shoe.math("SUBTRACT", shoe.z, 0.100)), 0.012, 0.004)
    sole = shoe.mix("#292629", "#211e21", shoe.maprange(shoe.z, 0.102, 0.098))
    shaded(shoe, shoe.mix(sole, "#161417", welt), 0.85, "#8a8a90")

    return [skin.mat,
            shirt.mat,
            flat("Collar", "#2a3b7a", 0.85, "#7f86b4"),
            flat("Trousers", "#1e2954", 0.85, "#7f86b4"),
            flat("Cap", "#293a7a", 0.85, "#7f86b4"),
            flat("Black", "#1f1e21", 0.85, "#8a8a90"),
            shoe.mat,
            flat("Hair", "#6a2d12", 0.85, "#a5745a"),
            flat("Nose", "#f7a26a", 0.85, "#e09468"),
            flat("Lid", "#f2a26c", 0.85, "#d98a5e"),
            flat("White", "#fdfbf6", 0.35, "#d8cfd0", 0.08),
            flat("Pupil", "#2a1c18", 0.5, "#ffffff", 0.02),
            flat("Gold", "#fbc42c", 0.35, "#d99a3c"),
            flat("Buckle", "#625d60", 0.7, "#8a8a90"),
            flat("Line", "#7a4526", 0.85, "#ffffff", 0.02),
            flat("Smile", "#8c3c18", 0.85, "#ffffff", 0.02)]
