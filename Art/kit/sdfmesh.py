"""Signed-distance modelling for organic models.

A Model is a list of shapes, each blended into what came before with a smooth union (k: how wide the blend is; 0 is a
hard crease) or cut away with a smooth difference. mesh() turns it into a Blender mesh: the inside voxels' outer faces,
a voxel remesh, then every vertex projected onto the true surface, so the result has the model's exact shape with no
stair steps and no balls. Per vertex it can also store:

    crease   0..1, high in the valley where two blended shapes meet (paint it dark: the line between two muscles)
    curv     the surface's curvature: positive on ridges and edges, negative in valleys (paint ridges lighter)
    carve    the index (+1) of the cut whose wall a vertex lies on, 0 elsewhere (a mouth or a socket gets its own
             material)

Shapes take studs; Ellipsoid, Cone (a round cone: a capsule with two radii), Box (a rounded box, can taper) and Wedge
(a slot whose thickness changes along it). numpy only, so it runs inside Blender.
"""
import math

import numpy as np

MARGIN = 0.35            # a shape is evaluated only within its bound plus k plus this


def frame(axis, side=(1.0, 0.0, 0.0)):
    """Rotation whose columns are the local x (toward side), y and z (along axis): local = (p - c) @ R."""
    z = np.asarray(axis, float)
    z = z / np.linalg.norm(z)
    x = np.asarray(side, float)
    x = x / np.linalg.norm(x)
    if abs(x @ z) > 0.95:
        x = np.array([0.0, 0.0, 1.0]) if abs(z[2]) < 0.9 else np.array([0.0, 1.0, 0.0])
    x = x - z * (x @ z)
    x = x / np.linalg.norm(x)
    return np.stack([x, np.cross(z, x), z], axis=1)


class Ellipsoid:
    def __init__(self, c, r, axis=(0, 0, 1), side=(1, 0, 0)):
        self.c, self.r, self.R = np.asarray(c, float), np.asarray(r, float), frame(axis, side)
        self.bound = float(max(r))

    def __call__(self, P):
        q = (P - self.c) @ self.R
        k0 = np.linalg.norm(q / self.r, axis=1)
        k1 = np.linalg.norm(q / (self.r * self.r), axis=1)
        return k0 * (k0 - 1.0) / np.maximum(k1, 1e-9)


class Cone:
    """A round cone from a (radius ra) to b (radius rb); flat < 1 squashes it front to back (the local y, square to
    side)."""

    def __init__(self, a, b, ra, rb, flat=1.0, side=(1, 0, 0)):
        self.a, b = np.asarray(a, float), np.asarray(b, float)
        self.L = float(np.linalg.norm(b - self.a))
        self.R = frame(b - self.a, side)
        self.ra, self.rb, self.flat = float(ra), float(rb), float(flat)
        self.c = (self.a + b) / 2
        self.bound = self.L / 2 + max(ra, rb) * max(1.0, flat)

    def __call__(self, P):
        q = (P - self.a) @ self.R
        qx, qy, qz = q[:, 0], q[:, 1] / self.flat, q[:, 2]
        L = self.L
        l2 = L * L
        rr = self.ra - self.rb
        a2 = l2 - rr * rr
        il2 = 1.0 / l2
        y = qz * L
        z = y - l2
        x2 = l2 * l2 * (qx * qx + qy * qy)
        y2, z2 = y * y * l2, z * z * l2
        k = math.copysign(1.0, rr) * rr * rr * x2 if rr else np.zeros_like(x2)
        d1 = np.sqrt(x2 + z2) * il2 - self.rb
        d2 = np.sqrt(x2 + y2) * il2 - self.ra
        d3 = (np.sqrt(np.maximum(x2 * a2 * il2, 0.0)) + y * rr) * il2 - self.ra
        out = np.where(np.sign(z) * a2 * z2 > k, d1, np.where(np.sign(y) * a2 * y2 < k, d2, d3))
        return out * min(1.0, self.flat)


class Box:
    """A rounded box: half sizes h, edges rounded by rr; taper > 0 widens it (x and y) toward the +axis end."""

    def __init__(self, c, h, rr=0.05, axis=(0, 0, 1), side=(1, 0, 0), taper=0.0):
        self.c, self.h, self.R = np.asarray(c, float), np.asarray(h, float), frame(axis, side)
        self.rr, self.taper = float(rr), float(taper)
        self.bound = float(np.linalg.norm(self.h)) * (1 + abs(taper))

    def __call__(self, P):
        q = (P - self.c) @ self.R
        if self.taper:
            s = 1 + self.taper * np.clip(q[:, 2] / self.h[2], -1, 1)
            q = q.copy()
            q[:, 0] /= s
            q[:, 1] /= s
        d = np.abs(q) - self.h + self.rr
        return np.linalg.norm(np.maximum(d, 0), axis=1) + np.minimum(d.max(axis=1), 0) - self.rr


class Wedge:
    """A slot: hx either side across (local x), from y0 to y1 along (local y), g0 thick at y0 and g1 at y1 (local z,
    the axis)."""

    def __init__(self, c, hx, y0, y1, g0, g1, axis=(0, 0, 1), side=(1, 0, 0)):
        self.c, self.R = np.asarray(c, float), frame(axis, side)
        self.hx, self.y0, self.y1, self.g0, self.g1 = hx, y0, y1, g0, g1
        self.bound = math.hypot(hx, max(abs(y0), abs(y1))) + max(g0, g1)

    def __call__(self, P):
        q = (P - self.c) @ self.R
        t = np.clip((q[:, 1] - self.y0) / (self.y1 - self.y0), 0, 1)
        g = self.g0 + (self.g1 - self.g0) * t
        return np.maximum.reduce([np.abs(q[:, 2]) - g / 2, self.y0 - q[:, 1], q[:, 1] - self.y1,
                                  np.abs(q[:, 0]) - self.hx])


def _blend(d, s, k, sub):
    """Smooth union (or difference) of the running field d with shape s: (new d, crease weight, shape wins)."""
    a = -d if sub else d             # a difference is max(d, -s) = -min(-d, s)
    if k > 0:
        h = np.clip(0.5 + 0.5 * (s - a) / k, 0.0, 1.0)
        nd = s * (1 - h) + a * h - k * h * (1 - h)
        w = 4 * h * (1 - h)
    else:
        h = (s >= a).astype(float)
        nd = np.minimum(a, s)
        w = np.zeros_like(a)
    return (-nd if sub else nd), w, h < 0.5


class Model:
    def __init__(self):
        self.ops = []

    def add(self, shape, k=0.1, crease=0.0):
        self.ops.append((shape, float(k), float(crease), False))
        return shape

    def sub(self, shape, k=0.02, crease=0.0):
        """Cuts shape away; returns its carve number (the vertex attribute "carve" holds it on the cut's walls)."""
        self.ops.append((shape, float(k), float(crease), True))
        return sum(1 for o in self.ops if o[3])

    # -------------------------------------------------------------- evaluation

    def evaluate(self, P, extras=False):
        P = np.asarray(P, float)
        n = len(P)
        d = np.full(n, 10.0)
        crease = np.zeros(n) if extras else None
        carve = np.zeros(n, np.int32) if extras else None
        carve_no = 0
        for shape, k, cw, sub in self.ops:
            if sub:
                carve_no += 1
            reach = shape.bound + k + MARGIN
            idx = np.nonzero(((P - shape.c) ** 2).sum(1) < reach * reach)[0]
            if not idx.size:
                continue
            nd, w, wins = _blend(d[idx], shape(P[idx]), k, sub)
            d[idx] = nd
            if extras:
                if cw:
                    crease[idx] = np.maximum(crease[idx], w * cw * np.exp(-(nd / 0.03) ** 2))
                if sub:
                    carve[idx[wins]] = carve_no
                else:
                    carve[idx[wins]] = 0
        return (d, crease, carve) if extras else d

    def grid(self, lo, hi, h):
        """The field on a regular grid (voxel centres lo + i * h): each shape fills only its own block."""
        lo = np.asarray(lo, float)
        n = np.ceil((np.asarray(hi, float) - lo) / h).astype(int) + 1
        D = np.full(tuple(n), 10.0, np.float32)
        axes = [lo[i] + h * np.arange(n[i]) for i in range(3)]
        for shape, k, _, sub in self.ops:
            reach = shape.bound + k + MARGIN
            a = np.clip(np.floor((shape.c - reach - lo) / h).astype(int), 0, n)
            b = np.clip(np.ceil((shape.c + reach - lo) / h).astype(int) + 1, 0, n)
            if np.any(b <= a):
                continue
            block = D[a[0]:b[0], a[1]:b[1], a[2]:b[2]]
            X, Y, Z = np.meshgrid(axes[0][a[0]:b[0]], axes[1][a[1]:b[1]], axes[2][a[2]:b[2]], indexing="ij")
            P = np.stack([X.ravel(), Y.ravel(), Z.ravel()], axis=1)
            nd, _, _ = _blend(block.ravel().astype(float), shape(P), k, sub)
            block[...] = nd.reshape(block.shape)
        return D

    def bounds(self):
        adds = [s for s, _, _, sub in self.ops if not sub]
        lo = np.min([s.c - s.bound for s in adds], axis=0)
        hi = np.max([s.c + s.bound for s in adds], axis=0)
        return lo - 0.1, hi + 0.1

    def project(self, V, iters=4, eps=1e-3, max_step=0.06):
        """Moves every point onto the surface (Newton steps along the field's gradient)."""
        V = np.array(V, float)
        E = np.eye(3) * eps
        for _ in range(iters):
            d = self.evaluate(V)
            g = np.stack([(self.evaluate(V + E[i]) - d) / eps for i in range(3)], axis=1)
            gg = np.maximum((g * g).sum(1), 1e-6)
            step = (d / gg)[:, None] * g
            size = np.linalg.norm(step, axis=1)
            step *= np.minimum(1.0, max_step / np.maximum(size, 1e-9))[:, None]
            V -= step
        return V

    def curvature(self, V, eps=0.03):
        """The field's Laplacian at each point (about twice the mean curvature: + on ridges, - in valleys)."""
        V = np.asarray(V, float)
        d0 = self.evaluate(V)
        lap = -6 * d0
        for i in range(3):
            e = np.zeros(3)
            e[i] = eps
            lap = lap + self.evaluate(V + e) + self.evaluate(V - e)
        return lap / (eps * eps)

    # -------------------------------------------------------------- to a Blender mesh

    def mesh(self, name, voxel=0.03, remesh=0.02, smooth=1, extras=True):
        import bpy

        lo, hi = self.bounds()
        D = self.grid(lo, hi, voxel)
        V, F = _voxel_faces(D < 0, lo, voxel)
        me = bpy.data.meshes.new(name)
        me.from_pydata(V.tolist(), [], F.tolist())
        obj = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(obj)
        _remesh(obj, remesh)
        _set_co(obj, self.project(_get_co(obj), iters=5))
        _remesh(obj, remesh)
        co = self.project(_get_co(obj), iters=3)
        if smooth:
            _set_co(obj, co)
            mod = obj.modifiers.new("Smooth", "SMOOTH")
            mod.factor, mod.iterations = 0.5, smooth
            _apply(obj)
            co = self.project(_get_co(obj), iters=2)
        _set_co(obj, co)
        if extras:
            _, crease, carve = self.evaluate(co, extras=True)
            curv = self.curvature(co)
            for attr, values, kind in (("crease", crease, "FLOAT"), ("curv", curv, "FLOAT"),
                                       ("carve", carve, "INT")):
                a = obj.data.attributes.new(attr, kind, "POINT")
                a.data.foreach_set("value", values.astype(np.int32 if kind == "INT" else np.float32))
        return obj


def _voxel_faces(inside, lo, h):
    """The outer faces of a block of voxels, wound outward: (vertices, quads)."""
    pad = np.pad(inside, 1)
    ny, nz = pad.shape[1] + 1, pad.shape[2] + 1

    def vid(i, j, k):
        return (i * ny + j) * nz + k

    quads = []
    # faces square to x, y and z: between voxel p and p + 1 along that axis, on corner plane p + 1
    for axis in range(3):
        a = np.moveaxis(pad, axis, 0)
        diff = a[1:] != a[:-1]
        p, u, v = np.nonzero(diff)
        out = a[:-1][p, u, v]                          # inside on the low side: the face looks +axis
        c = p + 1
        if axis == 0:
            q = [vid(c, u, v), vid(c, u + 1, v), vid(c, u + 1, v + 1), vid(c, u, v + 1)]
        elif axis == 1:                                  # moveaxis order: (y, x, z)
            q = [vid(u, c, v), vid(u, c, v + 1), vid(u + 1, c, v + 1), vid(u + 1, c, v)]
        else:                                            # (z, x, y)
            q = [vid(u, v, c), vid(u + 1, v, c), vid(u + 1, v + 1, c), vid(u, v + 1, c)]
        q = np.stack(q, axis=1)
        q[~out] = q[~out][:, ::-1]
        quads.append(q)
    quads = np.concatenate(quads)
    used, inverse = np.unique(quads.ravel(), return_inverse=True)
    i, rest = np.divmod(used, ny * nz)
    j, k = np.divmod(rest, nz)
    V = np.stack([i, j, k], axis=1).astype(float)
    V = np.asarray(lo, float) + (V - 1.5) * h
    return V, inverse.reshape(-1, 4)


def _get_co(obj):
    co = np.empty(len(obj.data.vertices) * 3)
    obj.data.vertices.foreach_get("co", co)
    return co.reshape(-1, 3)


def _set_co(obj, co):
    obj.data.vertices.foreach_set("co", np.asarray(co, np.float32).ravel())
    obj.data.update()


def _apply(obj):
    import bpy

    bpy.context.view_layer.update()
    new = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    old = obj.data
    obj.modifiers.clear()
    obj.data = new
    bpy.data.meshes.remove(old)
    new.name = obj.name


def _remesh(obj, size):
    mod = obj.modifiers.new("Remesh", "REMESH")
    mod.mode = "VOXEL"
    mod.voxel_size = size
    mod.adaptivity = 0.0
    _apply(obj)
