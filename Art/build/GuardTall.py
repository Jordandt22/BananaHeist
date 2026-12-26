"""The tall, skinny bank guard: 6 studs to the top of the cap, facing -Y, in the reference's A-pose.

    py -3 Art/kit/make.py GuardTall [--bake]

Measured from Vault/Reference Images/characters/guard_tall.png (front and side view, 109 pixels a stud). Soft shapes
(head, hair, shirt, trousers, arms, shoes) are distance fields turned into even quads, so they bend well once rigged;
hard ones (cap, collar, belt, badge) are lofts. Everything is one mesh, mirrored exactly left to right, except the
glint in the eyes.
"""
import math

TEX_SIZE = 1024
PREVIEW_RES = (750, 1000)

SKIN, SHIRT, TROUSERS, CAP, BLACK, SHOE, HAIR, NOSE, LID, WHITE, PUPIL, GOLD, BUCKLE, LINE = range(14)

EYE_C, EYE_R = (0.185, -0.285, 4.94), (0.153, 0.185, 0.229)
LID_Z = 4.955                                    # the bottom edge of the heavy eyelids
ARM = (0.574, 0.0, -0.819)                       # 35 degrees out from straight down
SHOULDER = (0.34, 0.05, 3.37)

# ---------------------------------------------------------------- the R15 rig (kit/rig15.py), in the A-pose above

ELBOW = tuple(s + a * 0.60 for s, a in zip(SHOULDER, ARM))
WRIST = (0.965, 0.045, 2.475)
RIG = {
    "joints": {"LowerTorso": (0, -0.075, 2.45), "UpperTorso": (0, -0.075, 2.66), "Head": (0, -0.030, 3.64),
               "UpperArm": SHOULDER, "LowerArm": ELBOW, "Hand": WRIST,
               "UpperLeg": (0.180, -0.083, 2.24), "LowerLeg": (0.262, -0.080, 1.27), "Foot": (0.322, 0.0, 0.36)},
    "arm_turn": 23,                              # leaves them 12 degrees out, so the big hands clear the hips
    "points": {"HatAttachment": ("Head", (0, 0.0, 5.95)), "GripAttachment": ("Hand", (1.125, 0.02, 2.06)),
               "ShoulderAttachment": ("UpperArm", (0.42, 0.05, 3.53))},
    "root": {"size": [1.4, 2.0, 1.0], "centre": [0, 3.30, -0.05]},          # Roblox studs, HumanoidRootPart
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
        mid = (lo + hi) / 2

        def put(**weights):
            for n, w in weights.items():
                W[v, ix[n]] = w
                own[v, ix[n]] = 1

        if mid[2] > 4.0:
            kind = "head"
            up = ramp(p[:, 2], 3.50, 3.78)       # the foot of the neck stays in the collar
            put(Head=up)
            W[v, ix["UpperTorso"]] = 1 - up
        elif hi[2] < 0.55:
            kind = "shoe"
            put(Foot=1)
        elif lo[2] > 2.45 and hi[2] < 2.80:
            kind = "belt"
            put(LowerTorso=1)
        elif lo[2] < 0.6 and hi[2] > 2.2:
            kind = "trousers"
            leg, shin = 1 - ramp(p[:, 2], 2.06, 2.42), 1 - ramp(p[:, 2], 1.15, 1.39)
            put(LowerTorso=1 - leg, UpperLeg=leg * (1 - shin), LowerLeg=leg * shin)
        elif lo[2] > 3.35:
            kind = "collar"
            put(UpperTorso=1)
        elif lo[2] < 2.2:
            kind = "arm"
            fore = ramp(along[v], 0.49, 0.71)
            hand = ramp(along[v], 1.00, 1.17)
            put(UpperArm=1 - fore, LowerArm=fore * (1 - hand), Hand=hand)
        elif lo[0] > 0.2:
            kind = "hem"
            put(UpperArm=1)
        else:
            kind = "shirt"
            # the sleeve moves with the arm, the body does not; in between, the weight spreads evenly over the cloth
            sleeve = (along[v] > 0.20) & (p[:, 0] > 0.40)
            body = (p[:, 0] < 0.22) | ((p[:, 0] < 0.375) & (p[:, 2] < 2.93))
            w = np.where(sleeve, 1.0, np.where(body, 0.0, 0.5))
            here = np.full(len(co), -1)
            here[v] = np.arange(len(v))
            t = tris[shell[tris[:, 0]] == s]
            e = here[np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])]
            e = np.concatenate([e, e[:, ::-1]])
            count = np.bincount(e[:, 0], minlength=len(v))
            for _ in range(600):
                mean = np.bincount(e[:, 0], w[e[:, 1]], len(v)) / np.maximum(count, 1)
                w = np.where(sleeve | body, w, mean)
            put(UpperTorso=1 - w, UpperArm=w)
            low = 1 - ramp(p[:, 2], 2.62, 2.82)  # tucked into the belt
            W[v] *= (1 - low)[:, None]
            W[v, ix["LowerTorso"]] += low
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

    # ------------------------------------------------------------ distance fields

    def smin(a, b, k):
        h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
        return b * (1 - h) + a * h - k * h * (1 - h)

    def smax(a, b, k):
        return -smin(-a, -b, k)

    def pchip(xs, ys):
        """Smooth curve through the stations without overshoot, sampled finely for np.interp."""
        xs, ys = np.asarray(xs, float), np.asarray(ys, float)
        h, d = np.diff(xs), np.diff(ys) / np.diff(xs)
        m = np.zeros(len(xs))
        m[0], m[-1] = d[0], d[-1]
        for i in range(1, len(xs) - 1):
            if d[i - 1] * d[i] > 0:
                w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
                m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
        t = np.linspace(xs[0], xs[-1], 400)
        i = np.clip(np.searchsorted(xs, t) - 1, 0, len(xs) - 2)
        s = (t - xs[i]) / h[i]
        y = ((1 + 2 * s) * (1 - s) ** 2 * ys[i] + s * (1 - s) ** 2 * h[i] * m[i]
             + s * s * (3 - 2 * s) * ys[i + 1] + s * s * (s - 1) * h[i] * m[i + 1])
        return lambda z: np.interp(z, t, y)

    def stack(stations, p=2.2, egg=0.0, k=0.04):
        """A body of cross-sections: (z, centre x, half width, front y, back y) from the bottom up. p > 2 is boxier;
        egg > 0 makes the back wider than the front; k rounds the two ends."""
        cols = list(zip(*stations))
        cx, hw, yf, yb = (pchip(cols[0], c) for c in cols[1:])
        z0, z1 = cols[0][0], cols[0][-1]

        def f(P):
            z = P[:, 2]
            c, hd = (yf(z) + yb(z)) / 2, (yb(z) - yf(z)) / 2
            x, y = P[:, 0] - cx(z), P[:, 1] - c
            w = hw(z) * (1 + egg * np.clip(y / hd, -1, 1))
            r = np.maximum((np.abs(x / w) ** p + np.abs(y / hd) ** p) ** (1 / p), 1e-3)
            rad = np.maximum(np.hypot(x, y), 1e-3 * np.minimum(w, hd))
            d = rad * (1 - 1 / r)
            return smax(smax(d, z - z1, k), z0 - z, k)
        return f

    class Field:
        """A distance function with a box around it; sym evaluates at |x|, so the shape is its own mirror image."""

        def __init__(self, fn, lo, hi, sym=True):
            self.fn, self.lo, self.hi, self.sym = fn, np.array(lo, float), np.array(hi, float), sym

        def __call__(self, P):
            P = np.array(P, float)
            if self.sym:
                P[:, 0] = np.abs(P[:, 0])
            return self.fn(P)

        def project(self, V, iters=4, eps=1e-3):
            V = np.array(V, float)
            for _ in range(iters):
                d = self(V)
                g = np.stack([(self(V + e) - self(V - e)) / (2 * eps) for e in np.eye(3) * eps], axis=1)
                step = (d / np.maximum((g * g).sum(1), 0.05))[:, None] * g
                size = np.linalg.norm(step, axis=1)
                V -= step * np.minimum(1.0, 0.05 / np.maximum(size, 1e-9))[:, None]
            return V

    def misfit(obj, field):
        """How badly the faces cut corners: the worst twentieth's distance to the true surface, plus folded faces."""
        n = len(obj.data.polygons)
        mid, nrm = np.empty(n * 3), np.empty(n * 3)
        obj.data.polygons.foreach_get("center", mid)
        obj.data.polygons.foreach_get("normal", nrm)
        mid, nrm = mid.reshape(-1, 3), nrm.reshape(-1, 3)
        off = np.sort(np.abs(field(mid)))[-max(1, n // 20):].mean()
        folded = (field(mid + nrm * 0.01) < field(mid - nrm * 0.01)).sum()
        return off + 0.01 * folded

    def quads(name, field, faces, mat, h=0.022, tries=3):
        """The field's surface as about this many even quads (QuadriFlow), mirrored exactly when it is symmetric."""
        axes = [np.arange(field.lo[i], field.hi[i] + h, h) for i in range(3)]
        G = np.stack(np.meshgrid(*axes, indexing="ij"), -1)
        inside = (field(G.reshape(-1, 3)) < 0).reshape(G.shape[:3])
        V, F = sm._voxel_faces(inside, field.lo, h)
        me = bpy.data.meshes.new(name)
        me.from_pydata(V.tolist(), [], F.tolist())
        obj = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(obj)
        for size in (h * 0.9, h * 1.1):
            sm._remesh(obj, size)
            sm._set_co(obj, field.project(sm._get_co(obj), 3))
        skin, best = obj.data.copy(), None
        for i, size in enumerate((1.1, 1.0, 1.23, 0.93, 1.37, 1.16, 1.05)):
            old, obj.data = obj.data, skin.copy()
            bpy.data.meshes.remove(old)
            sm._remesh(obj, h * size)
            ds.activate(obj)
            dense = len(obj.data.polygons)
            bpy.ops.object.quadriflow_remesh(target_faces=faces, use_mesh_symmetry=False, use_preserve_sharp=False,
                                             use_preserve_boundary=False, smooth_normals=False, seed=i)
            if len(obj.data.polygons) >= min(dense, 3 * faces):
                continue                         # a pinched edge in the skin, which QuadriFlow refuses: another grid
            sm._set_co(obj, field.project(sm._get_co(obj), 5))
            miss = misfit(obj, field)
            if best is None or miss < best[0]:
                best = (miss, obj.data.copy())
            tries -= 1
            if not tries:
                break
        if best is None:
            raise RuntimeError(f"{name}: QuadriFlow could not remesh it")
        obj.data = best[1]
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        if field.sym:
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=(0, 0, 0),
                                   plane_no=(1, 0, 0), clear_inner=True)
            bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=h * 0.4)
            for v in bm.verts:
                if v.is_boundary or abs(v.co.x) < 2e-4:
                    v.co.x = 0.0
        for _ in range(3):                       # even out the quads along the surface, then back onto it
            bm.normal_update()
            new = []
            for v in bm.verts:
                near = [e.other_vert(v).co for e in v.link_edges]
                d = sum(near, Vector()) / len(near) - v.co if near else Vector()
                new.append(v.co + (d - v.normal * d.dot(v.normal)) * 0.4)
            seam = [field.sym and v.co.x == 0.0 for v in bm.verts]
            for v, co, s in zip(bm.verts, field.project([p[:] for p in new], 3), seam):
                v.co = Vector(co)
                if s:
                    v.co.x = 0.0
        if field.sym:
            copy = bmesh.ops.duplicate(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:])["geom"]
            for v in copy:
                if isinstance(v, bmesh.types.BMVert):
                    v.co.x = -v.co.x
            bmesh.ops.reverse_faces(bm, faces=[f for f in copy if isinstance(f, bmesh.types.BMFace)])
            bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        for f in bm.faces:
            f.material_index = mat
        bm.to_mesh(obj.data)
        bm.free()
        return obj

    def cull(obj, *hiders):
        """Deletes the faces buried in other shapes: hiders are (field, how deep)."""
        co = sm._get_co(obj)
        hidden = np.zeros(len(co), bool)
        for field, depth in hiders:
            hidden |= field(co) < -depth
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(hidden[v.index] for v in f.verts)], context="FACES")
        bm.to_mesh(obj.data)
        bm.free()
        return obj

    def mirrored(obj):
        """The same piece on the other side."""
        twin = bpy.data.objects.new(obj.name + "_R", obj.data.copy())
        bpy.context.scene.collection.objects.link(twin)
        bm = bmesh.new()
        bm.from_mesh(twin.data)
        for v in bm.verts:
            v.co.x = -v.co.x
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        bm.to_mesh(twin.data)
        bm.free()
        return twin

    parts = []

    def both(obj):
        parts.extend((obj, mirrored(obj)))

    # ------------------------------------------------------------ head, neck and ears

    skull = stack([(3.38, 0, 0.125, -0.160, 0.080), (3.77, 0, 0.130, -0.170, 0.070), (3.88, 0, 0.146, -0.225, 0.070),
                   (3.99, 0, 0.180, -0.330, 0.085), (4.10, 0, 0.230, -0.398, 0.108), (4.21, 0, 0.278, -0.434, 0.145),
                   (4.32, 0, 0.314, -0.446, 0.215), (4.43, 0, 0.342, -0.444, 0.330), (4.65, 0, 0.392, -0.432, 0.475),
                   (4.87, 0, 0.418, -0.422, 0.545), (5.09, 0, 0.408, -0.415, 0.540), (5.34, 0, 0.380, -0.390, 0.480)],
                  egg=0.10)
    ear = sm.Ellipsoid((0.482, 0.290, 4.730), (0.128, 0.170, 0.226), axis=(0.10, 0.10, 1), side=(1, -0.40, 0))
    dish = sm.Ellipsoid((0.618, 0.216, 4.742), (0.085, 0.108, 0.152), axis=(0.10, 0.10, 1), side=(1, -0.40, 0))

    def ear_fn(P):
        return smax(ear(P), -dish(P), 0.03)

    skull_f = Field(skull, (-0.60, -0.55, 3.30), (0.60, 0.65, 5.45))
    head = quads("Head", skull_f, 700, SKIN)
    both(cull(quads("Ear", Field(ear_fn, (0.28, 0.02, 4.42), (0.72, 0.56, 5.04), sym=False), 130, SKIN, h=0.016, tries=2),
              (skull_f, 0.03)))

    # ------------------------------------------------------------ hair: the skull, a little bigger, behind a hairline

    def hair_fn(P):
        x, y, z = P.T
        step = 0.5 + 0.5 * np.tanh((4.80 - z) / 0.018)                      # the sideburn ends beside the ear
        line = 0.04 + 0.12 * step
        hem = 4.330 + 1.2 * np.maximum(np.abs(x) - 0.10, 0) ** 1.5            # the tufts below it are painted
        d = smax(skull(P) - 0.045, line - y, 0.035)
        return smax(d, hem - z, 0.035)

    hair = quads("Hair", Field(hair_fn, (-0.60, -0.05, 4.20), (0.60, 0.70, 5.45)), 640, HAIR, h=0.016)

    # ------------------------------------------------------------ face

    nose = sm.Ellipsoid((0, -0.590, 4.600), (0.168, 0.225, 0.168))
    parts.append(cull(ellipsoid_mesh(ds, "Nose", nose.c, nose.r, 16, 8, NOSE, axis="y"), (skull_f, 0.02)))

    eyeball = ellipsoid_mesh(ds, "Eye", EYE_C, EYE_R, 18, 10, WHITE)
    lid_r = [r + 0.016 for r in EYE_R]
    lid_field = Field(sm.Ellipsoid(EYE_C, lid_r), (0, 0, 0), (0, 0, 0))
    cull(eyeball, (skull_f, 0.02),
         (Field(lambda P: np.maximum(sm.Ellipsoid(EYE_C, lid_r)(P), LID_Z + 0.04 - P[:, 2]), (0, 0, 0), (0, 0, 0)), 0.0))
    both(eyeball)

    # the eyelid: the top of a slightly bigger ball, with a flat underside
    rings, top = [], EYE_C[2] + lid_r[2]
    for i in range(7):
        t = i / 7
        z = LID_Z + (top - LID_Z) * math.sin(t * math.pi / 2)
        s = math.sqrt(max(0.0, 1 - ((z - EYE_C[2]) / lid_r[2]) ** 2))
        rings.append(ds.ellipse_ring((EYE_C[0], EYE_C[1], z), (1, 0, 0), (0, 1, 0), lid_r[0] * s, lid_r[1] * s, 18))
    under = ds.ellipse_ring((EYE_C[0], EYE_C[1], LID_Z), (1, 0, 0), (0, 1, 0), lid_r[0] * 0.80, lid_r[1] * 0.80, 18)
    lid = ds.loft("Lid", [under] + rings, [LINE] + [LID] * 6, start=None, end=(EYE_C[0], EYE_C[1], top))
    both(cull(lid, (skull_f, 0.02)))

    def on_eye(x, z, lift):
        s = 1 - ((x - EYE_C[0]) / EYE_R[0]) ** 2 - ((z - EYE_C[2]) / EYE_R[2]) ** 2
        p = Vector((x, EYE_C[1] - EYE_R[1] * math.sqrt(max(s, 0.0)), z))
        return p + Vector([(p[i] - EYE_C[i]) / EYE_R[i] ** 2 for i in range(3)]).normalized() * lift

    def dot(name, cx, cz, rx, rz, lift, mat, segs=16):
        """A round spot lying on the eyeball, with a small rim so it never floats."""
        rings = [[on_eye(cx + rx * k * math.cos(2 * math.pi * i / segs), cz + rz * k * math.sin(2 * math.pi * i / segs),
                         lift * (1 if k < 1.0 else rim)) for i in range(segs)]
                 for k, rim in ((1.02, -1.0), (0.97, 1.0), (0.55, 1.0))]
        return ds.loft(name, rings, [mat] * 2, start=None, end=on_eye(cx, cz, lift))

    both(dot("Pupil", 0.150, 4.918, 0.086, 0.100, 0.012, PUPIL, 14))
    glint = dot("Glint", 0.150 + 0.045, 4.930, 0.012, 0.012, 0.017, WHITE, 6)
    parts.append(mirrored(glint))
    parts.append(dot("Glint", 0.150 - 0.045, 4.930, 0.012, 0.012, 0.017, WHITE, 6))     # same side on both, as light is
    bpy.data.objects.remove(glint)

    brow_line = [(0.322, 5.150, 0.028), (0.275, 5.200, 0.037), (0.200, 5.228, 0.042), (0.120, 5.226, 0.040)]
    brow_pts = [skull_f.project([(x, -0.40, z)], 8)[0] for x, z, _ in brow_line]
    brow_pts = [np.array([x, p[1] - 0.008, z]) for p, (x, z, _) in zip(brow_pts, brow_line)]
    path = ds.spline(brow_pts, 2)
    rr = np.interp(np.linspace(0, 3, len(path)), range(4), [b[2] for b in brow_line])
    ends = lambda i: 0.70 if i in (0, len(path) - 1) else 1.0
    brow = ds.sweep("Brow", path, lambda p: (0, -1, 0),
                    lambda i: [(a * 0.75 * rr[i] * ends(i), b * rr[i] * ends(i)) for a, b in ds.circle_profile(1, 6)],
                    [HAIR] * (len(path) - 1),
                    start=path[0] + (path[0] - path[1]).normalized() * 0.018,
                    end=path[-1] + (path[-1] - path[-2]).normalized() * 0.018)
    both(brow)

    # ------------------------------------------------------------ cap: built level, tipped back 16 degrees

    tip = math.radians(16.1)
    up, fwd = Vector((0, math.sin(tip), math.cos(tip))), Vector((0, -math.cos(tip), math.sin(tip)))
    mid = Vector((0, 0.125, 5.36))

    def cap_point(r, a, h):
        """a: the angle from the front; h: height over the top of the band."""
        return mid + Vector((r * math.sin(a), 0, 0)) + fwd * (r * math.cos(a)) + up * h

    def cap_ring(r, h, segs=28, lift=0.0, back=0.0):
        return [cap_point(r, 2 * math.pi * i / segs, h * (1 + lift * r / 0.64 * math.cos(2 * math.pi * i / segs)))
                + fwd * (back * (0.8 * math.cos(2 * math.pi * i / segs) - 1))
                for i in range(segs)]

    crown = [(0.480, -0.01), (0.548, 0.040), (0.604, 0.110), (0.627, 0.190), (0.620, 0.275), (0.582, 0.355),
             (0.490, 0.415), (0.270, 0.445)]
    parts.append(ds.loft("Crown", [cap_ring(r, h, lift=0.25) for r, h in crown], [CAP] * 7, start=None,
                         end=cap_point(0, 0, 0.452)))
    band = [(0.490, 0.008), (0.506, -0.012), (0.506, -0.172), (0.494, -0.186), (0.340, -0.172)]      # closed underneath: monkeys look up
    parts.append(ds.loft("Band", [cap_ring(r, h, back=0.025) for r, h in band], [BLACK] * 4, start=None, end=None))

    visor = []
    for i in range(17):
        a = math.radians(-84 + 168 * i / 16)
        reach = 0.350 * max(0.0, math.cos(a * 90 / 86)) ** 1.5
        fade = reach / 0.350
        drop = (0.150 + 0.100 * (1 - math.cos(a))) * fade ** 0.6
        prof = [(0.0, 0.034), (0.55, 0.036), (0.92, 0.028), (1.0, 0.0), (0.92, -0.028), (0.55, -0.032), (0.0, -0.030)]
        visor.append([cap_point(0.470 + (reach + 0.02 + 0.02 * fade) * t, a, -0.140 - drop * (0.35 * t + 0.65 * t * t) + e * (0.4 + 0.6 * fade))
                      for t, e in prof])
    parts.append(ds.loft("Visor", visor, [BLACK] * 16))

    shield = [(0, 5.915), (0.075, 5.872), (0.155, 5.850), (0.163, 5.735), (0.140, 5.635), (0.080, 5.568), (0, 5.525)]
    shield = shield + [(-x, z) for x, z in shield[-2:0:-1]]
    face_y = pchip([5.50, 5.60, 5.75, 5.92], [-0.375, -0.400, -0.412, -0.360])

    def shield_ring(k, out):
        return [Vector((x * k, float(face_y(5.72 + (z - 5.72) * k)) + 0.35 * (x * k) ** 2 - out, 5.72 + (z - 5.72) * k))
                for x, z in shield]

    parts.append(ds.loft("Badge", [shield_ring(1.0, -0.13), shield_ring(1.0, 0.020), shield_ring(0.90, 0.040),
                                   shield_ring(0.80, 0.030), shield_ring(0.45, 0.042)], [GOLD] * 4, start=None))

    # ------------------------------------------------------------ shirt

    torso = stack([(2.56, 0, 0.330, -0.330, 0.180), (2.70, 0, 0.350, -0.358, 0.196), (2.85, 0, 0.352, -0.362, 0.208),
                   (3.00, 0, 0.346, -0.340, 0.222), (3.20, 0, 0.342, -0.296, 0.238), (3.38, 0, 0.330, -0.256, 0.236),
                   (3.50, 0, 0.290, -0.228, 0.215), (3.60, 0, 0.200, -0.165, 0.165), (3.66, 0, 0.130, -0.110, 0.120)],
                  p=2.5)
    s0 = np.array(SHOULDER)
    s1 = s0 + np.array(ARM) * 0.345
    sleeve = sm.Cone(s0 + np.array([-0.012, 0.0, -0.012]), s0 + np.array(ARM) * 0.60 + np.array([0, 0.01, 0]), 0.168, 0.196,
                     flat=1.08)

    slope = sm.Cone((0.130, 0.010, 3.515), (0.325, 0.045, 3.365), 0.125, 0.165, flat=1.1)

    def shirt_fn(P):
        cuff = (P - s1) @ np.array(ARM)
        return smin(smin(torso(P), slope(P), 0.06), smax(sleeve(P), cuff, 0.030), 0.030)

    shirt_f = Field(shirt_fn, (-0.80, -0.45, 2.48), (0.80, 0.35, 3.75))
    shirt = quads("Shirt", shirt_f, 580, SHIRT, h=0.02)

    hem_rows = [(0.270, 0.170), (0.284, 0.183), (0.366, 0.190), (0.378, 0.182), (0.372, 0.152), (0.350, 0.095)]
    both(ds.loft("Hem", [ds.ellipse_ring(s0 + np.array(ARM) * d, (0.819, 0, 0.574), (0, 1, 0), r, r * 1.07, 18)
                         for d, r in hem_rows], [SHIRT] * 5, start=None, end=None))

    top_edge = [(0.004, -0.188, 3.540), (0.060, -0.186, 3.622), (0.110, -0.140, 3.690), (0.140, -0.060, 3.716),
                (0.136, 0.030, 3.732), (0.088, 0.084, 3.740), (0.0, 0.102, 3.742)]
    low_edge = [(0.016, -0.226, 3.522), (0.166, -0.252, 3.462), (0.214, -0.170, 3.540), (0.222, -0.060, 3.584),
                (0.208, 0.060, 3.600), (0.132, 0.132, 3.604), (0.0, 0.156, 3.606)]
    tops, lows = ds.spline(top_edge, 2), ds.spline(low_edge, 2)
    flap = []
    for t, b in zip(tops, lows):
        out = Vector((t.x + b.x, t.y + b.y + 0.06, 0.05)).normalized()
        m = (t + b) / 2 + out * 0.020
        flap.append([t - out * 0.012, t + out * 0.012 + Vector((0, 0, 0.012)), m + out * 0.016, b + out * 0.022,
                     b + out * 0.004 - Vector((0, 0, 0.014)), b - out * 0.030])
    both(ds.loft("Collar", flap, [SHIRT] * (len(flap) - 1), end=None))

    # ------------------------------------------------------------ belt

    def belt_ring(z, grow, segs=24):
        out = []
        for i in range(segs):
            a = 2 * math.pi * i / segs
            c, s = math.cos(a), math.sin(a)
            r = (abs(c) ** 2.5 + abs(s) ** 2.5) ** (-1 / 2.5)
            out.append(Vector((r * c * (0.352 + grow), -0.080 + r * s * (0.274 + grow), z)))
        return out

    belt = [(2.510, -0.040), (2.512, 0.012), (2.703, 0.012), (2.705, -0.040)]
    parts.append(ds.loft("Belt", [belt_ring(z, g) for z, g in belt], [BLACK] * 3, start=None, end=None))
    parts.append(ds.block("Buckle", (0, -0.385, 2.612), (0.300, 0.080, 0.250), 0.022, mat=BUCKLE))

    # ------------------------------------------------------------ trousers

    hips = stack([(2.235, 0, 0.318, -0.306, 0.158), (2.30, 0, 0.330, -0.322, 0.174), (2.40, 0, 0.334, -0.332, 0.186),
                  (2.58, 0, 0.338, -0.335, 0.185)], p=2.4, k=0.05)
    leg = stack([(0.28, 0.325, 0.193, -0.240, 0.238), (0.48, 0.320, 0.190, -0.240, 0.228),
                 (0.92, 0.288, 0.177, -0.256, 0.172), (1.36, 0.258, 0.163, -0.268, 0.112),
                 (1.80, 0.222, 0.153, -0.276, 0.100), (2.12, 0.192, 0.148, -0.288, 0.112),
                 (2.34, 0.180, 0.145, -0.290, 0.125)], p=2.3)

    def trousers_fn(P):
        return smin(hips(P), leg(P), 0.040)

    trousers = quads("Trousers", Field(trousers_fn, (-0.60, -0.42, 0.20), (0.60, 0.32, 2.66)), 580, TROUSERS)

    # ------------------------------------------------------------ arms: one skin from inside the sleeve to the fingers

    wrist = np.array((0.965, 0.045, 2.475))
    limb = [(sm.Cone(s0 + np.array(ARM) * 0.16, wrist, 0.122, 0.118, flat=0.90), 0.0),
            (sm.Cone(wrist, (1.085, 0.035, 2.325), 0.118, 0.165, flat=1.15), 0.05),
            (sm.Ellipsoid((1.135, 0.030, 2.235), (0.190, 0.245, 0.240), axis=ARM, side=(0.819, 0, 0.574)), 0.07)]
    fingers = [((1.250, -0.135, 2.215), (1.385, -0.165, 1.925), 0.110, 0.104),
               ((1.170, 0.030, 2.150), (1.280, 0.030, 1.845), 0.102, 0.106),
               ((1.085, 0.195, 2.180), (1.150, 0.208, 1.862), 0.098, 0.101)]
    thumb = sm.Cone((0.925, -0.030, 2.335), (0.820, -0.110, 2.035), 0.126, 0.108)

    def arm_fn(P):
        d = np.full(len(P), 10.0)
        for shape, k in limb:
            d = shape(P) if d[0] == 10.0 else smin(d, shape(P), max(k, 1e-3))
        f = np.full(len(P), 10.0)
        for a, b, ra, rb in fingers:
            f = smin(f, sm.Cone(a, b, ra, rb)(P), 0.004)
        d = smin(d, f, 0.022)
        return smin(d, thumb(P), 0.050)

    arm = quads("Arm", Field(arm_fn, (0.30, -0.36, 1.68), (1.56, 0.42, 3.44), sym=False), 640, SKIN, h=0.018, tries=5)

    # ------------------------------------------------------------ shoes: long, turned out, flat underneath

    turn = math.radians(34)
    toe = np.array((math.sin(turn), -math.cos(turn), 0))
    side = np.array((math.cos(turn), math.sin(turn), 0))
    centre = np.array((0.512, -0.225, 0.0))

    def shoe_fn(P):
        q = P - centre
        l, w, z = q @ toe / 0.592, q @ side / 0.262, (P[:, 2] - 0.02)
        height = 0.400 - 0.020 * np.clip(l, -1, 1)                          # a little lower at the toe
        w = w / (1 + 0.06 * np.clip(l, -1, 1))
        r = np.maximum((np.abs(l) ** 2.5 + np.abs(w) ** 2.5 + np.abs(z / height) ** 2.6) ** (1 / 2.4), 1e-3)
        rad = np.maximum(np.linalg.norm(np.stack([l * 0.592, w * 0.262, z]), axis=0), 1e-3)
        return smax(rad * (1 - 1 / r), -P[:, 2], 0.045)

    shoe_f = Field(shoe_fn, (0.02, -0.85, -0.06), (1.02, 0.40, 0.50), sym=False)
    shoe = quads("Shoe", shoe_f, 220, SHOE, h=0.02)

    # ------------------------------------------------------------ hide what is buried, then one mesh

    cap_inside = Field(lambda P: np.maximum(np.hypot(P[:, 0], (P - np.array(mid)) @ np.array(fwd)) - 0.50,
                                            -0.150 - (P - np.array(mid)) @ np.array(up)), (0, 0, 0), (0, 0, 0))
    trousers_f = Field(trousers_fn, (0, 0, 0), (0, 0, 0))
    leg_f = Field(leg, (0, 0, 0), (0, 0, 0))
    belt_inside = Field(lambda P: np.maximum(np.abs(P[:, 2] - 2.608) - 0.085, np.abs(P[:, 0]) - 0.36),
                        (0, 0, 0), (0, 0, 0))
    hair_f = Field(hair_fn, (0, 0, 0), (0, 0, 0))
    cull(head, (cap_inside, 0.0), (shirt_f, 0.05), (hair_f, 0.03))
    cull(hair, (cap_inside, 0.0), (skull_f, 0.02))
    cull(shirt, (belt_inside, 0.01))
    cull(trousers, (belt_inside, 0.01), (shoe_f, 0.03))
    # the arm ends just inside the cuff: higher up it would poke through the sleeve when he lifts it
    in_sleeve = Field(lambda P: (P - s0) @ np.array(ARM) - 0.25, (0, 0, 0), (0, 0, 0), sym=False)
    cull(arm, (shirt_f, 0.06), (in_sleeve, 0.0))
    cull(shoe, (leg_f, 0.04))
    parts.extend((head, hair, shirt, trousers))
    both(arm)
    both(shoe)

    for o in parts:
        print(f"[make] {o.name}: {ds.tris(o)} triangles")
    mats = materials(ds)
    for o in parts:                              # joining keeps each face's slot only if every part has the slots
        ds.set_materials(o, mats)
    guard = ds.join(parts, "GuardTall")
    ds.smooth(guard, 50)

    def detail(face):
        """Texture space by what players look at: the face most, the soles least."""
        c, m = face.center, face.material_index
        if m == SKIN and c.z > 3.75:
            return 2.0
        if m in (WHITE, PUPIL, LID, LINE, GOLD, NOSE):
            return 1.4
        if c.z < 0.06 and face.normal.z < -0.8:
            return 0.25
        return 0.9

    ds.unwrap_weighted(guard, detail, size=TEX_SIZE)
    return guard


def ellipsoid_mesh(ds, name, c, r, segs, rows, mat, axis="z"):
    """A ball stretched to radii r; axis is where its poles point (y: at the viewer, so the rings face forward)."""
    ends = []
    rings = []
    for i in range(1, rows):
        a = math.pi * i / rows
        s, h = math.sin(a), math.cos(a)
        if axis == "z":
            rings.append(ds.ellipse_ring((c[0], c[1], c[2] - r[2] * h), (1, 0, 0), (0, 1, 0), r[0] * s, r[1] * s, segs))
        else:
            rings.append(ds.ellipse_ring((c[0], c[1] - r[1] * h, c[2]), (1, 0, 0), (0, 0, 1), r[0] * s, r[2] * s, segs))
    if axis == "z":
        ends = [(c[0], c[1], c[2] - r[2]), (c[0], c[1], c[2] + r[2])]
    else:
        ends = [(c[0], c[1] - r[1], c[2]), (c[0], c[1] + r[1], c[2])]
    return ds.loft(name, rings, [mat] * (rows - 2), start=ends[0], end=ends[1])


def materials(ds):
    """Flat colours with a soft painted shadow where shapes meet, in slot order."""
    def flat(name, color, rough, shade, reach=0.16):
        g = ds.Graph(name)
        return g.finish(g.occlude(color, reach, shade), rough)

    skin = ds.Graph("Skin")
    # the bored mouth: a short straight line, and a fainter one under it
    front = skin.math("MULTIPLY", skin.maprange(skin.y, -0.36, -0.40), skin.maprange(skin.math("ABSOLUTE", skin.x),
                                                                                    0.104, 0.092))
    lines = skin.maprange(skin.math("ABSOLUTE", skin.math("SUBTRACT", skin.z, 4.322)), 0.011, 0.005)
    lower = skin.maprange(skin.math("ABSOLUTE", skin.math("SUBTRACT", skin.z, 4.268)), 0.012, 0.003, 0.0, 0.35)
    tone = skin.mix("#fdc18c", "#c48556", skin.math("MULTIPLY", front, skin.math("MAXIMUM", lines, lower)))
    # the hair's last bit at the nape is paint, with three soft tufts
    side = skin.math("ABSOLUTE", skin.x)
    hem = skin.math("ADD", 4.318, skin.math("MULTIPLY", 1.2, skin.math("POWER", skin.math("MAXIMUM", skin.math(
        "SUBTRACT", side, 0.10), 0.0), 1.5)))
    tuft = skin.math("POWER", skin.math("ABSOLUTE", skin.math("COSINE", skin.math("MULTIPLY", skin.x, math.pi / 0.214))),
                     0.6)
    hem = skin.math("SUBTRACT", hem, skin.math("MULTIPLY", tuft, 0.050))
    behind = skin.math("MULTIPLY", skin.maprange(skin.y, 0.165, 0.170), skin.math("MULTIPLY", skin.maprange(
        side, 0.345, 0.340), skin.maprange(skin.z, 4.52, 4.50)))
    nape = skin.math("MULTIPLY", behind, skin.maprange(skin.math("SUBTRACT", skin.z, hem),
                                                                                  -0.003, 0.003))
    tone = skin.mix(tone, "#6a2d12", nape)
    skin.finish(skin.occlude(tone, 0.16, "#d98a5e"), 0.85)

    return [skin.mat,
            flat("Shirt", "#2a3b7a", 0.85, "#7f86b4"),
            flat("Trousers", "#1e2954", 0.85, "#7f86b4"),
            flat("Cap", "#293a7a", 0.85, "#7f86b4"),
            flat("Black", "#1f1e21", 0.85, "#8a8a90"),
            flat("Shoe", "#292629", 0.85, "#8a8a90"),
            flat("Hair", "#6a2d12", 0.85, "#a5745a"),
            flat("Nose", "#f7a26a", 0.85, "#e09468"),
            flat("Lid", "#f2a26c", 0.85, "#d98a5e"),
            flat("White", "#fdfbf6", 0.35, "#d8cfd0", 0.08),
            flat("Pupil", "#2a1c18", 0.25, "#ffffff", 0.02),
            flat("Gold", "#fbc42c", 0.35, "#d99a3c"),
            flat("Buckle", "#625d60", 0.7, "#8a8a90"),
            flat("Line", "#5a2f1c", 0.85, "#ffffff", 0.02)]
