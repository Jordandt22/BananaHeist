"""The open wooden crate heaped with bananas: 6 studs long, 2.9 deep, 2.4 to the rim, about 4.6 to the top banana.

    py -3 Art/kit/make.py BananaCrate [--bake]

Measured from Vault/Reference Images/map/banana_crate.png (front and end view, 97 pixels a stud). One mesh: four L-shaped
corner posts with gold studs, four boards a side in front of a darker panel, and a heap of whole bananas whose hidden
faces are cut away. The long side faces -Y; the origin is on the floor, in the middle.
"""
import math

TEX_SIZE = 1024
PREVIEW_RES = (1200, 960)

(WOOD_X, WOOD_Y, POST, PANEL, GOLD, PEEL, TIP, FILL) = range(8)

HX, HY, HEIGHT = 3.00, 1.46, 2.38                # half the length and depth over the posts, and the posts' height
BOARDS = [(0.035, 0.408), (0.520, 1.015), (1.135, 1.640), (1.770, 2.300)]      # bottom and top of each board

# the heap: (x, y, z of the middle of the banana, the side it faces, roll, turn, how far the belly leans out), degrees
FRONT = [(-1.86, -0.84, 2.46, 6, 4), (-0.62, -0.90, 2.42, -5, -6), (0.62, -0.86, 2.47, 8, 5), (1.84, -0.88, 2.44, -7, -4),
         (-1.30, -0.66, 2.86, -11, 6), (0.02, -0.70, 2.84, 7, -5), (1.24, -0.66, 2.88, 13, 6),
         (-0.72, -0.48, 3.22, 9, -7), (0.60, -0.50, 3.24, -8, 5),
         (0.02, -0.34, 3.55, 5, 9)]
BACK = [(-1.80, -0.88, 2.44, -6, -5), (-0.60, -0.86, 2.47, 9, 6), (0.64, -0.90, 2.42, -4, -5), (1.88, -0.84, 2.46, 7, 5),
        (-1.22, -0.68, 2.87, 10, 5), (0.06, -0.66, 2.85, -9, 6), (1.32, -0.68, 2.86, -6, -6),
        (-0.58, -0.50, 3.23, -10, 7), (0.70, -0.48, 3.25, 11, -5),
        (-0.06, -0.36, 3.56, -7, -8)]
# more fruit further in, so the gaps show bananas: these are not pushed apart
INNER = [(-1.24, -0.58, 2.50, 8, 14), (0.00, -0.60, 2.52, -9, -12), (1.24, -0.58, 2.50, 6, -15), (-1.98, -0.36, 2.72, 12, 20),
         (1.96, -0.38, 2.70, -12, -18), (-0.66, -0.42, 2.96, -10, 14), (0.66, -0.40, 2.98, 9, -13), (-1.40, -0.22, 3.02, 14, -16),
         (1.44, -0.20, 3.00, -13, 15), (0.00, -0.22, 3.32, 6, 12), (-0.62, -0.10, 3.44, 16, -10), (0.66, -0.10, 3.42, -15, 12),
         (-1.26, -0.86, 2.24, 5, 3), (0.00, -0.88, 2.22, -4, -3), (1.26, -0.86, 2.24, -6, 4), (-2.22, -0.62, 2.26, 4, -42),
         (2.22, -0.62, 2.26, -4, 42), (-0.64, -0.93, 2.13, -3, 2), (0.66, -0.93, 2.14, 4, -2), (-1.92, -0.90, 2.12, 3, -4),
         (1.94, -0.90, 2.13, -3, 5)]
INNER_END = [(0.00, -2.28, 2.20, 3, 0), (0.00, -1.96, 2.52, -5, 4)]
END = [(0.04, -2.24, 2.46, -6, 5), (-0.05, -1.86, 2.84, 9, -16), (0.05, -1.44, 3.18, -9, 28)]


def heap():
    """Every banana as (middle, along, belly), after pushing apart the ones that share too much space."""
    import numpy as np

    found = []
    turned = [(FRONT, 0), (BACK, 180), (END, 90), ([(-x, y, z, -r + 3, -t) for x, y, z, r, t in END], 270),
              (INNER, 0), ([(x + 0.05, y, z + 0.02, -r, t) for x, y, z, r, t in INNER], 180),
              (INNER_END, 90), (INNER_END, 270)]
    for rows, side in turned:
        a = math.radians(side)
        spin = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        for x, y, z, roll, turn in rows:
            r, t, e = math.radians(roll), math.radians(turn), math.radians(28)
            along = np.array([math.cos(r) * math.cos(t), math.cos(r) * math.sin(t), math.sin(r)])
            belly = np.array([0, -math.sin(e), -math.cos(e)])
            belly -= along * (belly @ along)
            found.append([spin @ (x, y, z), spin @ along, spin @ (belly / np.linalg.norm(belly))])
    top = np.array([math.cos(math.radians(27)), math.sin(math.radians(27)), 0.05])
    belly = np.array([0.05, 0, -1.0])
    top /= np.linalg.norm(top)
    belly -= top * (belly @ top)
    found.insert(0, [np.array([0.02, 0, 3.98]), top, belly / np.linalg.norm(belly)])
    loose = len(found) - 2 * len(INNER) - 2 * len(INNER_END)
    found, inner = found[:loose], found[loose:]

    home = np.array([f[0] for f in found])
    beads = [np.stack([spine(f, math.radians(d))[0] - f[0] for d in (-74, -58, -40, -20, 0, 20, 40, 58, 74)]) for f in found]
    size = np.array([0.12, 0.15, 0.20, 0.225, 0.23, 0.225, 0.20, 0.15, 0.12])
    at = home.copy()
    for step in range(160):
        push = np.zeros_like(at)
        for i in range(len(at)):
            for j in range(i + 1, len(at)):
                if np.linalg.norm(at[i] - at[j]) > 2.0:
                    continue
                d = (at[i] + beads[i])[:, None] - (at[j] + beads[j])[None]
                gap = np.linalg.norm(d, axis=2) - size[:, None] - size[None]
                k = np.unravel_index(gap.argmin(), gap.shape)
                if gap[k] < 0:
                    way = d[k] / max(np.linalg.norm(d[k]), 1e-6) * gap[k] * -0.25
                    push[i] += way
                    push[j] -= way
        at += np.clip(push, -0.05, 0.05) + (home - at) * 0.06
    moved = np.linalg.norm(at - home, axis=1)
    print(f"[make] heap: {len(at)} bananas, moved {moved.mean():.2f} on average, {moved.max():.2f} at most")
    return [(a, f[1], f[2]) for a, f in zip(at, found)] + [tuple(f) for f in inner]


def spine(banana, angle):
    """The middle line of a banana, bent round a circle: the point at this angle from the middle, and the way out."""
    middle, along, belly = banana
    out = along * math.sin(angle) + belly * math.cos(angle)
    return middle - belly * 0.76 + out * 0.76, out


HALF = [(9, 0.256), (26, 0.247), (42, 0.223), (56, 0.176), (66.5, 0.102), (70.5, 0.116), (76.5, 0.114), (80.5, 0.070)]
BLUNT = [(9, 0.256), (26, 0.247), (42, 0.223), (54, 0.170), (61, 0.100)]              # an end buried in other fruit: no stem


def build(out_dir):
    import numpy as np
    import bmesh
    import bpy
    from mathutils import Vector

    import dsart as ds
    import human as hu

    parts = []

    # ------------------------------------------------------------ crate

    def corner(sx, sy, w=0.625, t=0.250, ch=0.045):
        """One post, L-shaped from above, with every outer edge chamfered."""
        rings = []
        for z, i in ((0.0, ch), (ch, 0.0), (HEIGHT - ch, 0.0), (HEIGHT, ch)):
            a, b, c = i, w - i, t - i
            pts = [(a + ch, a), (b - ch, a), (b, a + ch), (b, c - ch), (b - ch, c), (c, c), (c, b - ch), (c - ch, b),
                   (a + ch, b), (a, b - ch), (a, a + ch)]
            ring = [Vector((sx * (HX - u), sy * (HY - v), z)) for u, v in pts]
            rings.append(ring if sx * sy > 0 else ring[::-1])
        return ds.loft("Post", rings, [POST] * 3)

    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(corner(sx, sy))

    for k, (z0, z1) in enumerate(BOARDS):
        thick = 0.205 if k in (0, 3) else 0.130  # the top and bottom boards cover the edges of the panel
        z, h = (z0 + z1) / 2, z1 - z0
        for s in (-1, 1):
            parts.append(ds.block("Board", (0, s * (HY - 0.055 - thick / 2), z), (2 * HX - 1.16, thick, h), 0.030, mat=WOOD_X))
            parts.append(ds.block("BoardEnd", (s * (HX - 0.055 - thick / 2), 0, z), (2 * HY - 1.16, thick, h), 0.030, mat=WOOD_Y,
                                  axes=((0, 1, 0), (1, 0, 0), (0, 0, 1))))
    for s in (-1, 1):
        parts.append(ds.block("Panel", (0, s * (HY - 0.200), 1.16), (2 * HX - 0.50, 0.090, 2.02), 0.005, mat=PANEL))
        parts.append(ds.block("PanelEnd", (s * (HX - 0.200), 0, 1.16), (2 * HY - 0.50, 0.090, 2.02), 0.005, mat=PANEL,
                              axes=((0, 1, 0), (1, 0, 0), (0, 0, 1))))
    parts.append(ds.block("Floor", (0, 0, 0.10), (2 * HX - 0.40, 2 * HY - 0.40, 0.10), 0.005, mat=PANEL))

    def stud(c, out, side):
        """A gold dome on the face of a post."""
        c, out, side = Vector(c), Vector(out), Vector(side)
        up = out.cross(side)
        rings = [ds.ellipse_ring(c + out * h, side, up, r, r, 14) for h, r in ((-0.010, 0.186), (0.040, 0.166), (0.072, 0.104))]
        return ds.loft("Stud", rings, [GOLD] * 2, start=None, end=tuple(c + out * 0.088))

    for sx in (-1, 1):
        for sy in (-1, 1):
            for z in (0.335, 1.990):
                parts.append(stud((sx * (HX - 0.312), sy * HY, z), (0, sy, 0), (-sy, 0, 0)))
                parts.append(stud((sx * HX, sy * (HY - 0.312), z), (sx, 0, 0), (0, sx, 0)))

    # ------------------------------------------------------------ the heap: a dark yellow mound under whole bananas

    mound = [(2.02, 2.76, 1.22), (2.16, 2.40, 0.92), (2.42, 2.06, 0.68), (2.80, 1.62, 0.48), (3.20, 1.12, 0.34), (3.50, 0.62, 0.20)]

    def oval(z, a, b, n=24):
        square = 14 if z < 2.1 else 4            # the lowest ring fills the corners of the crate
        ring = []
        for i in range(n):
            t = 2 * math.pi * i / n
            c, s = math.cos(t), math.sin(t)
            r = (abs(c) ** square + abs(s) ** square) ** (-1 / square)
            ring.append(Vector((a * c * r, b * s * r, z)))
        return ring

    parts.append(ds.loft("Mound", [oval(*m) for m in mound], [FILL] * (len(mound) - 1), start=None, end=(0, 0, 3.60)))
    zs, ax, by = (np.array(c) for c in zip(*mound))

    def in_mound(P):
        a, b = np.interp(P[:, 2], zs, ax), np.interp(P[:, 2], zs, by)
        return ((np.abs(P[:, 0]) / a) ** 4 + (np.abs(P[:, 1]) / b) ** 4 < 0.93) & (P[:, 2] < 3.50) | (P[:, 2] < 2.00)

    bananas = heap()
    fine = np.radians(np.linspace(-80.5, 80.5, 41))
    radius = np.interp(np.degrees(fine), [-a for a, r in HALF[::-1]] + [a for a, r in HALF],
                       [r for a, r in HALF[::-1]] + [r for a, r in HALF])
    lines = [np.stack([spine(b, a)[0] for a in fine]) for b in bananas]
    stems = []                                   # which ends are clear of the other fruit
    for i, b in enumerate(bananas):
        stems.append([])
        for s in (-1, 1):
            c = spine(b, math.radians(s * 73.5))[0]
            stems[i].append(all((np.linalg.norm(line - c, axis=1) - radius).min() > -0.02 for j, line in enumerate(lines) if j != i)
                            and not in_mound(c[None])[0])
    solid = []                                   # each banana as it is built: a buried end stops early
    for (left, right), line in zip(stems, lines):
        deg = np.degrees(fine)
        has = (deg > (-80 if left else -57)) & (deg < (80 if right else 57))
        solid.append((line[has], radius[has]))
    for i, b in enumerate(bananas):
        square, free = Vector(np.cross(b[1], b[2])), stems[i]
        left, right = (HALF if f else BLUNT for f in free)
        rings = []
        for deg, r in [(-a, r) for a, r in left[::-1]] + right:
            c, out = spine(b, math.radians(deg))
            rings.append(ds.ellipse_ring(c, out, square, r, r * 0.97, 10))
        ends = [tuple(spine(b, math.radians(s * (82.5 if f else 63.5)))[0]) for s, f in zip((-1, 1), free)]
        o = ds.loft("Banana", rings, [TIP] * (3 * free[0]) + [PEEL] * (len(rings) - 1 - 3 * sum(free)) + [TIP] * (3 * free[1]),
                    start=ends[0], end=ends[1])
        co = np.array([v.co[:] for v in o.data.vertices])
        hidden = in_mound(co)
        for j, (line, r) in enumerate(solid):
            if j != i and np.linalg.norm(bananas[j][0] - b[0]) < 2.2:
                d = np.linalg.norm(co[:, None] - line[None], axis=2) - r[None]
                hidden |= d.min(1) < -0.030
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(hidden[v.index] for v in f.verts)], context="FACES")
        bm.to_mesh(o.data)
        bm.free()
        parts.append(o)

    count = {}
    for o in parts:
        count[o.name.split(".")[0]] = count.get(o.name.split(".")[0], 0) + ds.tris(o)
    print("[make] triangles:", count)
    mats = materials(ds)
    for o in parts:
        ds.set_materials(o, mats)
        ds.smooth(o, 80 if o.name.startswith(("Banana", "Stud", "Mound")) else 40)
    crate = ds.join(parts, "BananaCrate")
    cull_unseen(crate)
    find_holes(crate)

    def detail(face):
        c, m = face.center, face.material_index
        if face.normal.z < -0.8 and c.z < 0.2:
            return 0.2                           # the underside
        outward = c.x * face.normal.x + c.y * face.normal.y
        if m == PANEL:
            return 0.3 if outward > 0 else 0.1
        if m in (WOOD_X, WOOD_Y, POST) and outward < 0 and abs(face.normal.z) < 0.3 and c.z < 1.7:
            return 0.1                           # the inside of the crate, under the fruit
        if m == FILL:
            return 0.25
        if m == TIP:
            return 1.2                           # apart from the peel, for a clean edge between brown and yellow
        return 1.0

    ds.unwrap_weighted(crate, detail, margin=0.0025, size=TEX_SIZE)
    return crate


def cull_unseen(obj):
    """Deletes the faces that nobody can see from outside, at any height above the floor; the underside stays."""
    import bmesh
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    tree = BVHTree.FromBMesh(bm)
    ways = []
    for i in range(110):
        z = 1 - 2 * (i + 0.5) / 110
        a = i * 2.39996
        if z > -0.30:
            ways.append(Vector((math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z)))

    def seen(f):
        mid = f.calc_center_median()
        for p in [mid] + [v.co.lerp(mid, 0.15) for v in f.verts]:
            for w in ways:
                if w.dot(f.normal) > 0.10 and tree.ray_cast(p + f.normal * 0.003, w)[0] is None:
                    return True
        return False

    total = len(bm.faces)
    keep = {f for f in bm.faces if seen(f) or (f.normal.z < -0.5 and f.calc_center_median().z < 0.2)}
    print(f"[make] {len(keep)} faces in sight")
    keep |= {g for f in keep for e in f.edges for g in e.link_faces}     # one more row, so no gap can open
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f not in keep], context="FACES")
    print(f"[make] kept {len(keep)} of {total} faces")
    bm.to_mesh(obj.data)
    bm.free()


def find_holes(obj):
    """Looks at the crate from 90 directions and counts the rays that first meet the inside of a face."""
    import bmesh
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    tree = BVHTree.FromBMesh(bm)
    rays, bad = 0, []
    for i in range(140):
        z = 1 - 2 * (i + 0.5) / 140
        if z < -0.30:
            break
        a = i * 2.39996
        w = Vector((math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z))
        u = w.orthogonal().normalized()
        v = w.cross(u)
        for p in range(-34, 35):
            for q in range(-34, 35):
                hit, normal, _, _ = tree.ray_cast(Vector((0, 0, 2.3)) + w * 12 + (u * p + v * q) * 0.1, -w)
                if hit is not None:
                    rays += 1
                    if normal.dot(w) < -0.02 and hit.z > 0.3:
                        bad.append(hit)
    bm.free()
    spots = []
    for h in bad:
        if all((h - s).length > 0.3 for s in spots):
            spots.append(h)
    print(f"[make] holes: {len(bad)} of {rays} rays see the inside of a face, at", [tuple(round(c, 1) for c in s) for s in spots[:12]])


def materials(ds):
    """Painted wood with soft grain along each board, glossy fruit and gold, in slot order."""
    def shaded(g, color, rough, shade, reach=0.30, floor=0.10):
        ao = g.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 16
        ao.inputs["Distance"].default_value = reach
        # a face buried in another shape sees no light at all: it stays bright, or its dark texels bleed out along the
        # line where the two shapes meet
        dark = g.ramp(ao.outputs["AO"], [(0.0, "#ffffff"), (0.03, "#ffffff"), (floor, shade), (0.85, "#ffffff"), (1.0, "#ffffff")])
        return g.finish(g.mix(color, dark, 1.0, "MULTIPLY"), rough)

    def wood(name, stretch, light="#da7c22", dark="#c96f1c"):
        """stretch: how fine the grain is across x, y and z, in cycles a stud."""
        g = ds.Graph(name)
        grain = g.noise(vec=g.combine(g.math("MULTIPLY", g.x, stretch[0]), g.math("MULTIPLY", g.y, stretch[1]),
                                      g.math("MULTIPLY", g.z, stretch[2])), scale=1.0, detail=2.0, rough=0.45, distortion=0.15)
        color = g.ramp(grain, [(0.25, dark), (0.48, light), (0.80, "#e08a2e")])
        color = g.mix(color, "#f0a04a", g.math("MULTIPLY", g.edge(0.030), 0.55))       # worn, lighter edges
        return shaded(g, color, 0.62, "#8a4a26")

    def flat(name, color, rough, shade, reach=0.30):
        g = ds.Graph(name)
        return shaded(g, color, rough, shade, reach)

    peel = ds.Graph("Peel")
    geo = peel.nodes.new("ShaderNodeNewGeometry")
    up = peel._split(geo.outputs["Normal"])[2]
    tone = peel.ramp(peel.maprange(up, -0.9, 0.8), [(0.0, "#eda200"), (0.45, "#fcc80c"), (1.0, "#ffe02a")])
    shaded(peel, tone, 0.40, "#c9860c", reach=0.34)

    def gold():
        g = ds.Graph("Gold")
        geo = g.nodes.new("ShaderNodeNewGeometry")
        up = g._split(geo.outputs["Normal"])[2]
        return shaded(g, g.ramp(g.maprange(up, -0.75, 0.75), [(0.0, "#d99200"), (0.5, "#fcc010"), (1.0, "#ffe45c")]), 0.28,
                      "#c98a1e", 0.12)

    return [wood("WoodX", (0.35, 13.0, 13.0)),
            wood("WoodY", (13.0, 0.35, 13.0)),
            wood("Post", (13.0, 13.0, 0.35), light="#d97b22"),
            flat("Panel", "#9c4f12", 0.75, "#7a4a30"),
            gold(),
            peel.mat,
            flat("Tip", "#8a4e28", 0.60, "#8a6a5a", 0.15),
            flat("Fill", "#b8740a", 0.70, "#8a5a1e")]
