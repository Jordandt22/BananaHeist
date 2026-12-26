"""Shape tools for the human characters: distance fields turned into even quads, which bend well once rigged.

Taken from build/GuardTall.py (approved 2026-12-25, which keeps its own copy) so every later human shares them.
"""
import math

import bmesh
import bpy
import numpy as np
from mathutils import Vector

import dsart as ds
import sdfmesh as sm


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
        edge = sum(e.calc_length() for e in bm.edges) / len(bm.edges)
        for v in bm.verts:                       # onto the mirror plane, or the cut leaves slivers that shade as a pinch
            if abs(v.co.x) < 0.3 * edge:
                v.co.x = 0.0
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
