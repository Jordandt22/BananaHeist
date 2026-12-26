"""The getaway van: 16.4 studs long, 8 wide (8.8 over the mirrors), 9 high, with an open cargo bay behind two doors.

    py -3 Art/kit/make.py Van [--bake]

Measured from Vault/Reference Images/map/van.png (38 pixels a stud). The nose faces -Y; the origin is on the ground, in
the middle. Meshes: Van (body and bay), DoorLeft and DoorRight on the same maps (each swings on its hinge point), and
four wheels that share one small set of maps, so the game can open the doors and turn the wheels.
Shapes that sit on the body (glass, lights, grille) are drawn flat and dropped onto it: see Skin and patch().
"""
import math

TEX_SIZE = 2048
PREVIEW_RES = (1180, 660)
VIEWS = {"front": (0, -1, 0), "side": (1, 0, 0), "back": (0, 1, 0), "threequarter": (-0.75, -1, 0.07)}

(PAINT, GLASS, TRIM, LENS, RED, YELLOW, BAY, WELL, MIRROR) = range(9)

WHEEL_R, WHEEL_Z = 1.58, 1.58
AXLES = (-4.92, 5.13)
ARCH = 1.74                                      # the opening round a wheel
REAR, LEAN = 8.0, 0.045                          # the back leans forward this much for every stud up
HINGE_X = 2.90
# the hinge line stands upright behind the lowest edge of the leaning doors, so they clear the frame as they swing
POINTS = {"HingeLeft": (HINGE_X, REAR + 0.02, 5.2), "HingeRight": (-HINGE_X, REAR + 0.02, 5.2),
          "BayMiddle": (0.0, 3.3, 2.1)}
REPORT = {}

# the outline from the side: (y, top of the body)
TOP = [(-7.95, 3.50), (-7.90, 3.78), (-7.80, 4.05), (-7.68, 4.25), (-7.55, 4.42), (-7.42, 4.56), (-7.26, 4.69), (-7.10, 4.81),
       (-6.95, 4.91), (-6.63, 5.10), (-6.32, 5.27), (-6.10, 5.38), (-5.92, 5.49), (-5.78, 5.62), (-5.62, 5.80), (-5.37, 6.10),
       (-5.05, 6.48), (-4.74, 6.84), (-4.42, 7.21), (-4.11, 7.55), (-3.79, 7.89), (-3.47, 8.20), (-3.16, 8.44), (-2.84, 8.61),
       (-2.53, 8.72), (-2.21, 8.79), (-1.60, 8.86), (-0.60, 8.90), (0.60, 8.92), (1.90, 8.94), (3.20, 8.95), (4.50, 8.95),
       (5.60, 8.94), (6.50, 8.92), (7.00, 8.90), (7.30, 8.88), (7.60, 8.85), (7.80, 8.74), (7.93, 8.61), (8.00, 8.46)]
# the outline from above: (y, half the width)
NOSE = [(-7.95, 1.10), (-7.90, 1.62), (-7.80, 2.02), (-7.68, 2.32), (-7.55, 2.57), (-7.42, 2.78), (-7.26, 2.99), (-7.10, 3.17),
        (-6.95, 3.30), (-6.63, 3.52), (-6.32, 3.67), (-6.10, 3.73), (-5.92, 3.76), (-5.62, 3.79), (-5.05, 3.80)]
TAIL = [(7.00, 3.80), (7.30, 3.79), (7.60, 3.75), (7.80, 3.66), (7.93, 3.54), (8.00, 3.40)]
# half the width at each height, before the roof's rounding
WIDTH = [(0.9, 3.76), (1.8, 3.80), (4.0, 3.80), (4.5, 3.76), (4.9, 3.70), (5.3, 3.61), (6.2, 3.42), (7.1, 3.22), (7.8, 3.05),
         (8.2, 2.95), (9.0, 2.76)]


def interp(table, t):
    import numpy as np
    return float(np.interp(t, [a for a, _ in table], [b for _, b in table]))


def back_plane(z):
    return REAR - LEAN * (z - 2.2)


# ---------------------------------------------------------------- outlines in a plane

def rounded(points, longest=0.5, steps=4):
    """A closed outline from corners (a, b, radius), with extra points along straight edges."""
    out, n = [], len(points)
    for i, (a, b, r) in enumerate(points):
        p, q = points[i - 1][:2], points[(i + 1) % n][:2]
        def toward(t):
            d = math.dist(t, (a, b))
            k = min(r, d * 0.48) / d
            return (a + (t[0] - a) * k, b + (t[1] - b) * k)
        s, e = toward(p), toward(q)
        for k in range(steps + 1):
            t = k / steps
            out.append(tuple((1 - t) ** 2 * s[j] + 2 * t * (1 - t) * (a, b)[j] + t * t * e[j] for j in (0, 1)))
    dense = []
    for i, p in enumerate(out):
        q = out[(i + 1) % len(out)]
        k = max(1, math.ceil(math.dist(p, q) / longest))
        dense += [(p[0] + (q[0] - p[0]) * j / k, p[1] + (q[1] - p[1]) * j / k) for j in range(k)]
    if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(dense, dense[1:] + dense[:1])) < 0:
        dense.reverse()
    return dense


def inset(outline, d):
    """Moves a counter-clockwise outline inward by d (outward if negative)."""
    out, n = [], len(outline)
    for i, p in enumerate(outline):
        a, b = outline[i - 1], outline[(i + 1) % n]
        u = (p[0] - a[0], p[1] - a[1])
        v = (b[0] - p[0], b[1] - p[1])
        lu, lv = math.hypot(*u) or 1e-9, math.hypot(*v) or 1e-9
        n1, n2 = (-u[1] / lu, u[0] / lu), (-v[1] / lv, v[0] / lv)
        m = (n1[0] + n2[0], n1[1] + n2[1])
        k = d / max(0.35, (1 + n1[0] * n2[0] + n1[1] * n2[1]))
        out.append((p[0] + m[0] * k, p[1] + m[1] * k))
    return out


def mirror(outline):
    return [(-a, b) for a, b in outline][::-1]


# ---------------------------------------------------------------- shapes dropped onto the body

class Skin:
    """The plain body: finds the point on it, and the way out, for a spot drawn in one of the views."""

    def __init__(self, obj):
        import bmesh
        from mathutils.bvhtree import BVHTree
        self.bm = bmesh.new()
        self.bm.from_mesh(obj.data)
        self.bm.normal_update()
        self.bm.faces.ensure_lookup_table()
        self.tree = BVHTree.FromBMesh(self.bm)

    def ray(self, start, way):
        from mathutils import Vector
        from mathutils.interpolate import poly_3d_calc
        hit, _, index, _ = self.tree.ray_cast(Vector(start), Vector(way))
        if hit is None:
            raise ValueError(f"nothing hit from {start} along {way}")
        verts = self.bm.faces[index].verts
        normal = Vector()
        for v, w in zip(verts, poly_3d_calc([v.co for v in verts], hit)):
            normal += v.normal * w
        return hit, normal.normalized()

    def front(self, x, z):
        return self.ray((x, -20, z), (0, 1, 0))

    def back(self, x, z):
        return self.ray((x, 20, z), (0, -1, 0))

    def side(self, s):
        return lambda y, z: self.ray((s * 20, y, z), (-s, 0, 0))

    def corner(self, s):
        """Round the nose: the angle from straight ahead (degrees), seen from a line 5 studs ahead of the middle."""
        def cast(angle, z):
            a = math.radians(angle)
            way = (s * math.sin(a), -math.cos(a))
            return self.ray((way[0] * 20, -5.0 + way[1] * 20, z), (-way[0], -way[1], 0))
        return cast


def sheet(ds, name, rows, mat, out=None, loop=False, tip=None):
    """A surface through rows of points; out(point) is the way it must face. loop closes every row, tip closes the end."""
    import bmesh
    import bpy
    bm = bmesh.new()
    grid = [[bm.verts.new(p) for p in row] for row in rows]
    n = len(grid[0])
    for a, b in zip(grid, grid[1:]):
        for j in range(n if loop else n - 1):
            bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))
    if tip is not None:
        t = bm.verts.new(tip)
        for j in range(n if loop else n - 1):
            bm.faces.new((grid[-1][j], grid[-1][(j + 1) % n], t))
    for f in bm.faces:
        f.material_index = mat
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if out is not None:
        bm.normal_update()
        if sum(f.normal.dot(out(f.calc_center_median())) * f.calc_area() for f in bm.faces) < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def patch(ds, name, outline, cast, steps, mat, fill=(0.62, 0.28), dome=0.0, unit=1.0):
    """A shape that lies on the body. outline: in the units of cast. steps: (how far in, how high) from the edge
    inwards; fill: the rings between the last step and the middle (none: an open ring, for a frame). dome: how much
    higher the middle is. unit: what one step inwards is in the outline's first number (degrees for a corner)."""
    from mathutils import Vector
    flat = [(a / unit, b) for a, b in outline]
    rows, ways = [], []

    def drop(points, high):
        row = []
        for a, b in points:
            p, n = cast(a * unit, b)
            ways.append(n)
            row.append(p + n * high)
        rows.append(row)

    for d, high in steps:
        last = inset(flat, d)
        drop(last, high)
    tip = None
    if fill:
        ca, cb = sum(a for a, _ in last) / len(last), sum(b for _, b in last) / len(last)
        for k in fill:
            drop([(ca + (a - ca) * k, cb + (b - cb) * k) for a, b in last], high + dome * (1 - k * k))
        p, n = cast(ca * unit, cb)
        tip = p + n * (high + dome)
    way = sum(ways, Vector()).normalized()
    return sheet(ds, name, rows, mat, lambda p: way, loop=True, tip=tip)


def pillow(ds, name, center, half, r, mat, axes=((1, 0, 0), (0, 1, 0), (0, 0, 1)), turn=None, steps=3, corner=3):
    """A soft box: half sizes along the axes; r rounds the edges, turn (a, b corners) the outline seen along axis 0."""
    from mathutils import Vector
    c, (u, v, w) = Vector(center), (Vector(a).normalized() for a in axes)
    turn = turn or r
    rings = []
    ends = [(-half[0] + r - r * math.cos(k / steps * math.pi / 2), r - r * math.sin(k / steps * math.pi / 2)) for k in range(steps + 1)]
    for off, i in ends + [(-o, i) for o, i in ends[::-1]]:
        a, b, q = half[1] - i, half[2] - i, max(0.012, turn - i)
        ring = []
        for sx, sy, start in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
            for k in range(corner + 1):
                t = math.radians(start + 90 * k / corner)
                ring.append(c + u * off + v * (sx * (a - q) + q * math.cos(t)) + w * (sy * (b - q) + q * math.sin(t)))
        rings.append(ring)
    return ds.loft(name, rings, [mat] * (len(rings) - 1))


# ---------------------------------------------------------------- the body

def section(y, top):
    """One slice across the body, from the middle of the floor round to the middle of the roof (right half)."""
    wide = min(interp(NOSE, y), interp(TAIL, y)) / 3.80
    low = interp([(-7.95, 1.55), (-7.80, 1.30), (-7.50, 1.12), (-7.0, 1.02), (-6.5, 1.0), (7.3, 1.0), (7.8, 1.08), (8.0, 1.25)], y)
    rh = interp([(-7.95, 0.45), (-7.3, 0.75), (-6.3, 0.95), (-5.7, 0.70), (-5.2, 0.60), (-3.5, 0.60), (-2.2, 1.05), (7.3, 1.05), (8.0, 0.60)], y)
    rv = interp([(-7.95, 0.40), (-7.3, 0.60), (-6.3, 0.70), (-5.7, 0.65), (-3.5, 0.75), (-2.2, 0.85), (7.3, 0.85), (8.0, 0.48)], y)
    w = lambda z: wide * interp(WIDTH, z)
    crown = 0.06 * wide
    foot, neck = low + 0.28, top - rv
    pts = [(0.0, low), (0.5 * (w(low) - 0.28), low), (w(low) - 0.28, low), (w(low) - 0.08, low + 0.08)]
    pts += [(w(foot + (neck - foot) * k / 11), foot + (neck - foot) * k / 11) for k in range(12)]
    x0, x1 = w(neck), w(neck) - rh - (0.18 * wide)
    for k in range(1, 8):
        a = math.radians(90 * k / 7)
        pts.append((x1 + (x0 - x1) * math.cos(a) ** 0.92, neck + (rv - crown) * math.sin(a) ** 0.95))
    pts += [(x1 * k, top - crown * k * k) for k in (0.66, 0.33, 0.0)]
    lean = LEAN * interp([(4.5, 0.0), (5.4, 0.15), (6.6, 0.75), (7.6, 1.0)], y)
    return [(x, y - lean * (z - 2.2), z) for x, z in pts]


def shell(ds):
    from mathutils import Vector
    rings = []
    for y, top in TOP:
        half = section(y, top)
        rings.append([Vector(p) for p in half] + [Vector((-x, b, z)) for x, b, z in half[-2:0:-1]])
    return ds.loft("Body", rings, [PAINT] * (len(rings) - 1))


def subtract(obj, tool):
    """Cuts tool out of obj; the faces it leaves keep the tool's material."""
    import bpy
    m = obj.modifiers.new("Cut", "BOOLEAN")
    m.operation, m.object, m.solver = "DIFFERENCE", tool, "EXACT"
    with bpy.context.temp_override(active_object=obj, object=obj, selected_objects=[obj]):
        bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(tool, do_unlink=True)
    if not obj.data.polygons:
        raise ValueError("the cut left nothing: does an outline cross itself?")


def door_outline(d=0.0):
    """The opening in the back (x, z), both doors together; d makes it smaller."""
    half = [(2.90, 2.21, 0.42), (2.87, 5.10, 0.9), (2.60, 8.24, 0.62)]
    return inset(rounded(half + [(-x, z, r) for x, z, r in half[::-1]], longest=9.0), d)


def plan(u):
    """The outline from above as a line: the point this far along from the middle of the nose, and the way out."""
    pts = [(0.0, -7.95), (0.55, -7.95)] + [(x, y) for y, x in NOSE] + [(3.80, 4.0)]
    return along(pts, u)


def plan_back(u):
    pts = [(0.0, 8.0), (3.05, 8.0)] + [(x, y) for y, x in TAIL[::-1]] + [(3.80, -3.0)]
    return along(pts, u)


def along(pts, u):
    import numpy as np
    line = np.array(pts, dtype=float)
    dist = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    at = lambda t: np.array([np.interp(t, dist, line[:, 0]), np.interp(t, dist, line[:, 1])])
    way = at(u + 0.22) - at(max(0.0, u - 0.22)) if u > 0.22 else np.array([1.0, 0.0])
    way /= np.linalg.norm(way)
    n = np.array([way[1], -way[0]])
    return at(u), n if line[0, 1] < 0 else -n         # the nose is walked the other way round than the tail


def reach(pts_of, y_end):
    """How far along an outline it passes y_end."""
    lo, hi = 0.5, 9.0
    first = pts_of(0.0)[0][1]
    for _ in range(40):
        mid = (lo + hi) / 2
        if abs(pts_of(mid)[0][1] - first) < abs(y_end - first):
            lo = mid
        else:
            hi = mid
    return lo


def bumper(ds, name, pts_of, top_of, end_of, thick, bend):
    """A soft dark band round the nose or the tail. top_of(x): its upper edge; end_of(z): where it stops, at the wheel."""
    from mathutils import Vector
    rows = [(-0.12, 1.00), (0.04, 1.0), (0.62, 0.975), (0.90, 0.925), (1.00, 0.84), (1.05, 0.62), (1.02, 0.44), (0.86, 0.28), (0.40, 0.14),
            (-0.7, 0.045), (-2.4, 0.0)]
    whole = reach(pts_of, end_of(1.9))
    stops = sorted({0.0, 0.12, 0.24, 1.0} | {round(b / whole, 4) for b in bend})
    rings = []
    for s in (-1, 1):
        half = []
        for t in stops:
            ring = []
            u_mid = whole * t
            top = top_of(abs(pts_of(u_mid)[0][0]))
            for off, h in rows:
                z = 0.95 + (top - 0.95) * h
                u = reach(pts_of, end_of(z)) * t
                p, way = pts_of(u)
                grow = thick * (1 + 0.55 * max(0.0, t - 0.5) / 0.5)
                q = p + way * grow * off
                ring.append(Vector((s * q[0], q[1], z)))
            half.append(ring)
        rings = half[::-1] + rings if s < 0 else rings + half[1:]
    return ds.loft(name, rings, [TRIM] * (len(rings) - 1))


def flare(ds, name, skin, s, axle, front):
    """The raised lip over a wheel, resting on the body; it stops where the bumper starts and at the sill."""
    from mathutils import Vector
    prof = [(ARCH + 0.05, None), (ARCH, 0.10), (ARCH + 0.03, 0.17), (ARCH + 0.12, 0.215), (ARCH + 0.26, 0.205), (ARCH + 0.41, 0.14),
            (ARCH + 0.53, 0.06), (ARCH + 0.62, 0.012), (ARCH + 0.67, -0.05)]
    rows = []
    n = 20
    for i in range(n + 1):
        row = []
        for r, h in prof:
            low, high = math.asin((1.02 - WHEEL_Z) / r), math.asin((2.72 - WHEEL_Z) / r)
            a0, a1 = (high, math.pi - low) if front else (low, math.pi - high)
            a = a0 + (a1 - a0) * i / n                       # 0 points to the nose
            y, z = axle - r * math.cos(a), WHEEL_Z + r * math.sin(a)
            p, _ = skin.side(s)(y, max(z, 1.35))
            fade = 0.35 + 0.65 * min(1.0, max(0.0, (z - 1.0) / 1.1))
            row.append(Vector((p.x + s * (h * fade if h > 0 else h) if h is not None else s * 3.25, y, z)))
        rows.append(row)
    shut = lambda row: [Vector((s * 3.25, p.y, p.z)) for p in row]       # closes the two ends, seen from below
    rows = [shut(rows[0])] + rows + [shut(rows[-1])]
    return sheet(ds, name, rows, PAINT, lambda p: Vector((s, 0, 0)))


def door(ds, s):
    """One rear door: a slab with soft edges that fills its half of the opening, with a small gap all round."""
    from mathutils import Vector
    half = [(2.90, 2.21, 0.42), (2.87, 5.10, 0.9), (2.60, 8.24, 0.62), (0.012, 8.24, 0.09), (0.012, 2.21, 0.09)]
    line = rounded([(x, z, r) for x, z, r in half], longest=9.0)
    rings = []
    for d, deep in ((0.036, 0.00), (0.018, 0.010), (0.009, 0.04), (0.009, 0.24)):
        rings.append([Vector((s * x, back_plane(z) - 0.012 - deep, z)) for x, z in inset(line, d)])
    obj = ds.loft("Door", rings, [PAINT] * 3)
    for f in obj.data.polygons:
        if f.normal.y < -0.5:
            f.material_index = BAY
    lean = Vector((0, -LEAN, 1)).normalized()
    out = Vector((0, 1, LEAN)).normalized()
    at = Vector((s * 0.63, back_plane(4.63) + 0.08, 4.63))
    grip = pillow(ds, "Grip", at, (0.17, 0.275, 0.63), 0.13, TRIM, axes=(out, (1, 0, 0), lean), turn=0.25, corner=4)
    inner = pillow(ds, "Pull", (s * 0.42, back_plane(4.6) - 0.30, 4.6), (0.08, 0.10, 0.42), 0.05, TRIM,
                   axes=(out, (1, 0, 0), lean), turn=0.09, steps=1)
    return [obj, grip, inner]


def wheel(ds, mats):
    """One wheel round the x axis, its face towards +X, at the origin."""
    from mathutils import Vector
    prof = [(0.0, 0.985, 1), (0.36, 0.965, 1), (0.51, 0.925, 1), (0.585, 0.83, 1), (0.61, 0.735, 1), (0.67, 0.785, 1), (0.78, 0.815, 1),
            (0.865, 0.80, 1), (0.895, 0.735, 1), (0.90, 0.68, 0), (0.95, 0.70, 0), (1.03, 0.80, 0), (1.16, 0.895, 0), (1.30, 0.905, 0),
            (1.42, 0.84, 0), (1.505, 0.72, 0), (1.56, 0.56, 0), (1.58, 0.36, 0), (1.58, -0.40, 0), (1.55, -0.62, 0), (1.46, -0.79, 0), (1.32, -0.88, 0), (0.70, -0.88, 0),
            (0.0, -0.88, 0)]
    segs, rings = 36, []
    for r, x, _ in prof[1:-1]:
        rings.append([Vector((x, r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs))) for i in range(segs)])
    obj = ds.loft("Wheel", rings, [m for _, _, m in prof[2:-1]], start=(prof[0][1], 0, 0), end=(prof[-1][1], 0, 0))
    for f in obj.data.polygons:
        if f.material_index == 1 and f.center.x < 0.2:
            f.material_index = 0
    ds.set_materials(obj, mats)
    ds.smooth(obj, 60)
    return obj


def build(out_dir):
    import bmesh
    import bpy
    from mathutils import Matrix, Vector

    import dsart as ds

    mats, wheel_mats = paints(ds), wheel_paints(ds)
    body = shell(ds)
    skin = Skin(body)
    parts = []

    # ------------------------------------------------------------ glass, in soft frames of body paint
    def window(name, outline, cast, bow=0.0):
        parts.append(patch(ds, name, outline, cast, [(-0.02, -0.03), (0.0, 0.028)], GLASS, fill=(0.8, 0.55, 0.28), dome=bow))
        parts.append(patch(ds, name + "Frame", outline, cast, [(-0.38, -0.03), (-0.30, 0.012), (-0.19, 0.045), (-0.08, 0.058), (-0.01, 0.045),
                                                               (0.02, -0.01)], PAINT, fill=()))

    shield = [(2.96, 5.62, 0.32), (2.66, 6.95, 1.2), (2.30, 8.22, 0.34)]
    window("Windscreen", rounded(shield + [(-x, z, r) for x, z, r in shield[::-1]], longest=0.55), skin.front, 0.13)
    pane = [(-1.55, 5.42, 0.22), (-1.55, 7.90, 0.26), (-2.55, 7.92, 0.55), (-3.55, 6.92, 0.9), (-4.62, 5.44, 0.30)]
    for s in (-1, 1):
        window("SideGlass", rounded(pane, longest=0.55), skin.side(s))

    # ------------------------------------------------------------ the face
    grille = [(1.62, 4.14, 0.28), (2.04, 3.74, 0.30), (1.62, 2.50, 0.42)]
    line = rounded(grille + [(-x, z, r) for x, z, r in grille[::-1]], longest=0.35)
    parts.append(patch(ds, "Grille", line, skin.front, [(0.0, -0.05), (0.0, 0.07), (0.04, 0.14), (0.13, 0.18), (0.23, 0.155), (0.29, 0.09), (0.31, 0.045)],
                       TRIM, fill=(0.75, 0.5, 0.25)))
    for z, wide, tall in ((3.535, 1.60, 0.20), (3.03, 1.44, 0.19)):
        xs = [wide * math.sin(math.radians(-90 + 180 * k / 12)) for k in range(13)]
        hits = [skin.front(x, z) for x in xs]
        size = lambda i, w=wide, t=tall, q=xs: max(0.08, min(1.0, math.sqrt(max(0.0, w - abs(q[i])) / 0.16)))
        parts.append(ds.sweep("Bar", [p + n * 0.02 for p, n in hits], [n for _, n in hits],
                              lambda i, t=tall, f=size: [(0.13 * f(i) * math.cos(a), t * f(i) * math.sin(a))
                                                         for a in (2 * math.pi * k / 10 for k in range(10))], [TRIM] * 12))
    lens = [(38.5, 4.02, 2), (48, 4.35, 9), (58, 4.62, 9), (69, 4.70, 6), (71.5, 4.36, 5), (68, 3.90, 6), (62.5, 3.58, 5), (45, 3.44, 8)]
    degree = 16.0                                # degrees along the nose to a stud
    for s in (-1, 1):
        shape = [(a / degree, z) for a, z in _soft([(a, z) for a, z, _ in lens], degree)]
        if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(shape, shape[1:] + shape[:1])) < 0:
            shape.reverse()
        parts.append(patch(ds, "Lens", [(a * degree, z) for a, z in shape], skin.corner(s),
                           [(0.0, -0.05), (0.0, 0.03), (0.03, 0.075), (0.10, 0.11)], LENS, fill=(0.6, 0.28), dome=0.05, unit=degree))
        cast = skin.corner(s)
        way = ds.spline([(29.5, 4.07, 0), (37, 4.17, 0), (46, 4.42, 0), (55, 4.66, 0), (62, 4.81, 0), (69, 4.77, 0), (76, 4.63, 0), (80, 4.59, 0)], 3)
        hits = [cast(p.x, p.y) for p in way]
        n = len(hits) - 1
        slim = lambda i, n=n: min(1.0, 0.35 + i * 0.25, 0.02 + (n - i) * 0.115)      # flat where it runs into the stripe
        parts.append(ds.sweep("Brow", [p + w * min(0.015, (n - i) * 0.006 - 0.012) for i, (p, w) in enumerate(hits)], [w for _, w in hits],
                              lambda i, f=slim: [(0.125 * f(i) * math.cos(a), 0.185 * min(1, 0.65 + i * 0.2) * math.sin(a))
                                                 for a in (2 * math.pi * k / 10 for k in range(10))], [YELLOW] * n))

    # ------------------------------------------------------------ bumpers, wheel lips, trim
    ramp = lambda x, a, b, lo, hi: lo + (hi - lo) * (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
    corner = lambda t: (2.46 + 0.88 * t * (1 - t) + 0.48 * t * t, 2.16 + 0.60 * t * t)      # follows the doors' corner

    def tail_top(x):
        t = min((k / 60 for k in range(61)), key=lambda k: abs(corner(k)[0] - x))
        return corner(t)[1]
    circle = lambda z, r=ARCH + 0.02: math.sqrt(max(0.0, r * r - (z - WHEEL_Z) ** 2))
    parts.append(bumper(ds, "BumperFront", plan, lambda x: ramp(x, 1.60, 2.62, 2.12, 2.76), lambda z: AXLES[0] - circle(z), 0.17,
                        [1.45, 1.65, 1.85, 2.05, 2.25, 2.45, 2.65, 2.85, 3.05, 3.3, 3.55]))
    parts.append(bumper(ds, "BumperRear", plan_back, tail_top, lambda z: AXLES[1] + circle(z), 0.16,
                        [2.0, 2.4, 2.55, 2.68, 2.78, 2.86, 2.92, 3.0, 3.15, 3.35, 3.55, 3.75, 4.0, 4.35]))
    for s in (-1, 1):
        for axle in AXLES:
            parts.append(flare(ds, "Flare", skin, s, axle, axle < 0))
        parts.append(pillow(ds, "SideTrim", (s * 3.80, 0.15, 2.41), (0.15, 2.76, 0.33), 0.11, TRIM, turn=0.17, steps=2))
        parts.append(pillow(ds, "Handle", (s * 3.79, -1.96, 4.60), (0.17, 0.57, 0.265), 0.12, TRIM, turn=0.24, corner=4))
        parts.append(pillow(ds, "HandleTop", (s * 3.80, -1.96, 4.83), (0.13, 0.26, 0.13), 0.09, TRIM, turn=0.12, steps=2))
        # mirrors: a soft head on a short arm, a pad where it meets the door
        parts.append(pillow(ds, "Mirror", (s * 3.95, -3.86, 5.96), (0.47, 0.47, 0.72), 0.22, TRIM, turn=0.33, steps=4, corner=5))
        parts.append(pillow(ds, "MirrorArm", (s * 3.55, -4.28, 5.62), (0.30, 0.42, 0.28), 0.14, TRIM, turn=0.22, steps=2))
        parts.append(pillow(ds, "MirrorGlass", (s * 3.95, -3.395, 5.96), (0.02, 0.36, 0.60), 0.012, MIRROR,
                            axes=((0, 1, 0), (1, 0, 0), (0, 0, 1)), turn=0.18, steps=1))
        # lights at the back
        tail = [(3.46, 5.26, 0.24), (3.60, 3.04, 0.26), (2.95, 3.04, 0.26), (2.95, 5.26, 0.24)]
        shape = rounded(tail if s > 0 else [(-x, z, r) for x, z, r in tail], longest=0.45)
        parts.append(patch(ds, "TailLight", shape, skin.back, [(0.0, -0.06), (0.0, 0.05), (0.04, 0.11), (0.12, 0.145)], RED, fill=(0.5,), dome=0.02))
    brake = [(0.92, 8.35, 0.13), (0.92, 8.64, 0.13)]
    parts.append(patch(ds, "BrakeLight", rounded(brake + [(-x, z, r) for x, z, r in brake[::-1]], longest=0.45), skin.back,
                       [(0.0, -0.06), (0.0, 0.05), (0.03, 0.065), (0.08, 0.08)], RED, fill=(0.5,)))

    # ------------------------------------------------------------ wipers, lying on the glass
    for x0, x1 in ((-2.40, -0.06), (0.44, 2.66)):
        spot = lambda x, z, h: (lambda p, n: p + n * h)(*skin.front(x, z))
        parts.append(ds.prism("Pivot", spot(x0, 5.60, 0.0), skin.front(x0, 5.60)[1], 0.115, 0.20, segs=10, chamfer=0.05, mat=TRIM))
        mid = x0 + (x1 - x0) * 0.62
        ends = [spot(x0, 5.60, 0.13), spot(x0 + (mid - x0) * 0.5, 5.68, 0.15), spot(mid, 5.76, 0.13)]
        parts.append(ds.sweep("Arm", ends, lambda p: (0, -0.6, 0.8), ds.circle_profile(0.050, 6), [TRIM] * 2))
        ends = [spot(x0 + (x1 - x0) * k, 5.80 - 0.09 * k, 0.10) for k in (0.36, 0.58, 0.80, 1.0)]
        parts.append(ds.sweep("Blade", ends, lambda p: (0, -0.6, 0.8), ds.circle_profile(0.080, 6), [TRIM] * 3))

    # ------------------------------------------------------------ cut the body: door opening, bay, wheel wells
    def tool(name, rings, mat):
        o = ds.loft(name, rings, [mat] * (len(rings) - 1))
        ds.set_materials(o, mats)
        return o

    ds.set_materials(body, mats)
    hole = door_outline(-0.004)
    subtract(body, tool("Recess", [[Vector((x, back_plane(z) + d, z)) for x, z in hole] for d in (-0.27, 0.6)], BAY))
    room = inset(rounded([(2.88, 2.12, 0.34), (2.86, 5.10, 0.9), (2.60, 8.22, 0.62), (-2.60, 8.22, 0.62), (-2.86, 5.10, 0.9), (-2.88, 2.12, 0.34)],
                         longest=9.0), 0.13)
    bay = tool("Bay", [[Vector((x, -0.9, z)) for x, z in room], [Vector((x, back_plane(z) - 0.1, z)) for x, z in room]], BAY)
    for s in (-1, 1):
        box = pillow(ds, "WheelBox", (s * 2.55, AXLES[1], 2.6), (0.95, 2.05, 1.06), 0.10, BAY, turn=0.30, steps=2)
        ds.set_materials(box, mats)
        subtract(bay, box)
    subtract(body, bay)
    for s in (-1, 1):
        for axle in AXLES:
            r, segs = ARCH + 0.16, 28
            rings = [[Vector((s * x, axle + r * math.cos(2 * math.pi * i / segs), WHEEL_Z + r * math.sin(2 * math.pi * i / segs)))
                      for i in range(segs)] for x in (1.78, 5.0)]
            subtract(body, tool("Well", rings, WELL))
    print("[make] body after the cuts:", ds.tris(body), "triangles")

    doors = {}
    for i, s in enumerate((1, -1), start=1):     # +x is the van's left side
        pieces = door(ds, s)
        for o in pieces:
            ds.set_materials(o, mats)
        doors[i] = pieces

    count = {}
    for o in [body] + parts + doors[1] + doors[2]:
        count[o.name.split(".")[0]] = count.get(o.name.split(".")[0], 0) + ds.tris(o)
    print("[make] triangles:", count)
    for o in parts:
        ds.set_materials(o, mats)
    for o in [body] + parts:
        ds.smooth(o, 50)
        ds.mark_piece(o, 0)
    for i, pieces in doors.items():
        for o in pieces:
            ds.smooth(o, 50)
            ds.mark_piece(o, i)
    van = ds.join([body] + parts + doors[1] + doors[2], "Van")
    van["pieces"] = "DoorLeft,DoorRight"
    bm = bmesh.new()
    bm.from_mesh(van.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(van.data)
    bm.free()

    seen = in_sight(van)

    def detail(face):
        m = face.material_index
        if m == WELL:
            return 0.15
        if m == BAY:
            return 0.45
        if not seen[face.index]:
            return 0.10
        if face.normal.z < -0.8 and face.center.z < 1.4:
            return 0.12                          # the underside
        if m in (LENS, RED):
            return 1.2
        return 1.0

    ds.unwrap_weighted(van, detail, margin=0.0015, size=TEX_SIZE)

    # ------------------------------------------------------------ wheels: one shape, four places
    first = wheel(ds, wheel_mats)
    first["tex_size"] = 512
    ds.unwrap_weighted(first, lambda f: 0.35 if f.normal.x < -0.7 else 1.0, margin=0.006, size=512)
    wheels = []
    for name, s, axle in (("WheelFrontLeft", 1, AXLES[0]), ("WheelFrontRight", -1, AXLES[0]),
                          ("WheelRearLeft", 1, AXLES[1]), ("WheelRearRight", -1, AXLES[1])):
        o = bpy.data.objects.new(name, first.data.copy())
        bpy.context.scene.collection.objects.link(o)
        o.data.name = name
        o["custom_uv"], o["tex_size"] = True, 512
        turn = Matrix.Identity(4) if s > 0 else Matrix.Rotation(math.pi, 4, "Z")
        o.data.transform(Matrix.Translation((s * 2.885, axle, WHEEL_Z)) @ turn)
        if wheels:
            o["maps_from"] = "WheelFrontLeft"
        wheels.append(o)
        POINTS[name] = (s * 2.885, axle, WHEEL_Z)
    bpy.data.objects.remove(first, do_unlink=True)

    REPORT["doors"] = swing(van)
    print("[make] doors:", REPORT["doors"])
    return [van] + wheels


def _soft(points, unit):
    """A smooth closed curve through corners given in degrees and studs."""
    out, n = [], len(points)
    for i in range(n):
        p0, p1, p2, p3 = (points[(i + k) % n] for k in (-1, 0, 1, 2))
        far = math.dist((p1[0] / unit, p1[1]), (p2[0] / unit, p2[1]))
        steps = max(3, round(far / 0.12))
        for k in range(steps):
            t = k / steps
            out.append(tuple(0.5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                    + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    return out


def in_sight(obj):
    """For every face: can it be seen from outside, with the doors shut? Hidden faces get little texture space."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    me = obj.data
    tree = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    ways = []
    for i in range(70):
        z = 1 - 2 * (i + 0.5) / 70
        a = i * 2.39996
        if z > -0.45:
            ways.append(Vector((math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z)))
    out = []
    for p in me.polygons:
        spots = [p.center] + [me.vertices[i].co.lerp(p.center, 0.12) for i in p.vertices]
        out.append(any(w.dot(p.normal) > 0.12 and tree.ray_cast(q + p.normal * 0.004, w)[0] is None for q in spots for w in ways))
    print(f"[make] {sum(out)} of {len(out)} faces in sight")
    return out


def swing(van):
    """Opens each door in steps and says at which angle it first touches the body."""
    from mathutils import Matrix, Vector
    from mathutils.bvhtree import BVHTree
    me = van.data
    tag = [d.value for d in me.attributes["piece"].data]
    co = [v.co.copy() for v in me.vertices]
    faces = {k: [tuple(p.vertices) for p in me.polygons if tag[p.index] == k] for k in (0, 1, 2)}
    rest = BVHTree.FromPolygons(co, faces[0])
    out = {}
    for k, name, s in ((1, "HingeLeft", 1), (2, "HingeRight", -1)):
        pin = Vector(POINTS[name])
        hits = []
        for deg in (0, 2, 5, 10, 20, 40, 60, 80, 90, 100, 110, 120, 140):
            m = Matrix.Translation(pin) @ Matrix.Rotation(math.radians(-s * deg), 4, "Z") @ Matrix.Translation(-pin)
            moved = BVHTree.FromPolygons([m @ c for c in co], faces[k])
            n = len(rest.overlap(moved))
            if n:
                hits.append((deg, n))
        out[name] = hits
    return out


# ---------------------------------------------------------------- paint

def paints(ds):
    """In slot order. The body's stripe, seams and pressed panels are drawn by position, so they run across the doors."""
    def shaded(g, color, rough, dark, reach=0.45, normal=None, own=False):
        ao = g.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 16
        ao.only_local = own
        ao.inputs["Distance"].default_value = reach
        # a face with no light at all is buried in another shape: it stays bright, or it bleeds dark along the join
        shade = g.ramp(ao.outputs["AO"], [(0.0, "#ffffff"), (0.03, "#ffffff"), (0.10, dark), (0.80, "#ffffff"), (1.0, "#ffffff")])
        return g.finish(g.mix(color, shade, 1.0, "MULTIPLY"), rough, normal)

    def tones(g, down, flat, up, top):
        return g.ramp(g.maprange(g.nz, -1.0, 1.0), [(0.05, down), (0.42, flat), (0.56, flat), (0.80, up), (1.0, top)])

    def box(g, u, v, cu, cv, hu, hv, r):
        """How far outside (positive) or inside a rounded box a spot is."""
        q = [g.math("ADD", g.math("ABSOLUTE", g.math("SUBTRACT", a, c)), r - h) for a, c, h in ((u, cu, hu), (v, cv, hv))]
        inside = g.math("MINIMUM", g.math("MAXIMUM", *q), 0.0)
        far = [g.math("POWER", g.math("MAXIMUM", a, 0.0), 2.0) for a in q]
        return g.math("SUBTRACT", g.math("ADD", inside, g.math("SQRT", g.math("ADD", *far))), r)

    both = lambda g, *m: m[0] if len(m) == 1 else g.math("MULTIPLY", m[0], both(g, *m[1:]))

    # ---- body
    g = ds.Graph("Paint")
    side = g.maprange(g.math("ABSOLUTE", g.nx), 0.55, 0.70)
    base = tones(g, "#2c3b54", "#445b80", "#56729e", "#5f7da9")
    base = g.mix(base, "#33445f", g.maprange(g.z, 3.6, 1.0, 0.0, 0.75))
    # the stripe: level along the van, bending down to the headlights
    t = g.maprange(g.y, -1.0, -6.5)
    upper = g.math("SUBTRACT", 5.16, g.math("MULTIPLY", g.math("POWER", t, 2.7), 0.47))
    lower = g.math("SUBTRACT", 4.46, g.math("MULTIPLY", g.math("POWER", t, 2.6), 0.62))
    over, under = g.math("SUBTRACT", upper, g.z), g.math("SUBTRACT", g.z, lower)
    stripe = both(g, g.maprange(over, -0.012, 0.012), g.maprange(under, -0.012, 0.012), g.maprange(g.y, -6.95, -6.93))
    gold = tones(g, "#d99a00", "#ffc90a", "#ffd83a", "#ffe04a")
    color = g.mix(base, gold, stripe)
    # seams of the cab door and the fuel flap; the pressed panel in the side
    line = lambda d, w: g.maprange(g.math("ABSOLUTE", d), w, w * 0.45)
    seam = both(g, line(g.math("SUBTRACT", g.y, -1.08), 0.028), g.maprange(g.z, 8.0, 7.6), side)
    front_seam = both(g, line(g.math("SUBTRACT", g.y, -4.71), 0.028), g.maprange(g.z, 5.25, 5.15), side)
    flap_d = box(g, g.y, g.z, 2.62, 3.66, 0.56, 0.52, 0.18)
    left = g.maprange(g.x, 2.0, 2.1)
    flap = both(g, line(flap_d, 0.030), side, left)
    seams = g.math("MAXIMUM", g.math("MAXIMUM", seam, front_seam), flap)
    color = g.mix(color, "#27303f", g.math("MULTIPLY", seams, 0.58))
    panel_d = box(g, g.y, g.z, 3.15, 6.95, 3.95, 1.24, 0.46)
    pressed = g.maprange(panel_d, 0.05, -0.13)
    rim = both(g, g.maprange(panel_d, 0.10, -0.02), g.maprange(panel_d, -0.30, -0.02), side)
    color = g.mix(color, "#2a3a54", g.math("MULTIPLY", rim, g.maprange(g.z, 6.2, 8.0, 0.25, 0.75)))
    color = g.mix(color, "#3f5577", g.math("MULTIPLY", both(g, pressed, side), 0.6))
    # the upper half of the doors sits a little deeper than the frame round it
    edge = g.math("SUBTRACT", g.math("SUBTRACT", 3.375, g.math("MULTIPLY", g.z, 0.093)), g.math("ABSOLUTE", g.x))
    deep = g.math("MINIMUM", edge, g.math("SUBTRACT", 8.24, g.z))
    shadow = both(g, g.maprange(deep, 0.42, 0.0), g.maprange(deep, -0.02, 0.0), g.maprange(g.ny, 0.6, 0.8), g.maprange(g.z, 5.16, 5.9))
    color = g.mix(color, "#293750", g.math("MULTIPLY", shadow, 0.60))
    height = g.math("SUBTRACT", g.math("SUBTRACT", 1.0, g.math("MULTIPLY", both(g, pressed, side), 0.6)), g.math("MULTIPLY", seams, 0.35))
    paint = shaded(g, color, 0.38, "#4a5468", normal=g.bump(height, 0.8, 0.10))

    # ---- glass, with a light streak on the windscreen
    g = ds.Graph("Glass")
    color = g.ramp(g.maprange(g.z, 5.4, 8.2), [(0.0, "#3dbcf8"), (1.0, "#5fcbff")])
    up = g.maprange(g.z, 5.75, 8.0)
    lo = g.math("ADD", -2.70, g.math("MULTIPLY", up, 0.52))
    hi = g.math("ADD", -2.08, g.math("MULTIPLY", g.math("POWER", up, 1.7), 1.15))
    streak = both(g, g.maprange(g.math("SUBTRACT", g.x, lo), -0.02, 0.02), g.maprange(g.math("SUBTRACT", hi, g.x), -0.02, 0.02),
                  g.maprange(g.math("SUBTRACT", g.math("SUBTRACT", 7.98, g.z), g.math("MULTIPLY", g.math("POWER", g.math("ABSOLUTE", g.math("ADD", g.x, 1.62)), 4.0), 0.9)), -0.02, 0.02),
                  g.maprange(g.math("ABSOLUTE", g.nx), 0.6, 0.5))
    glass = shaded(g, g.mix(color, "#a4e6ff", g.math("MULTIPLY", streak, 0.85)), 0.16, "#2f7fb4", reach=0.25)

    def plain(name, colors, rough, dark, reach=0.3, edge=None, mark=None):
        g = ds.Graph(name)
        color = tones(g, *colors)
        if edge:
            color = g.mix(color, edge, g.math("MULTIPLY", g.edge(0.05), 0.5))
        if mark:
            color = mark(g, color)
        return shaded(g, color, rough, dark, reach)

    def fog(g, color):
        """The two pressed shapes in the front bumper."""
        d = box(g, g.math("ABSOLUTE", g.x), g.z, 2.88, 1.84, 0.50, 0.30, 0.17)
        front = g.maprange(g.y, -6.4, -6.5)
        ring = both(g, g.maprange(g.math("ABSOLUTE", d), 0.055, 0.015), front)
        color = g.mix(color, "#1a1b1f", both(g, g.maprange(d, 0.03, -0.03), front, 0.6))
        return g.mix(color, "#08090a", g.math("MULTIPLY", ring, 0.8))

    trim = plain("Trim", ("#17191c", "#26282d", "#393c43", "#41444c"), 0.55, "#60626a", edge="#50535c", mark=fog)

    # ---- headlight glass with its orange corner
    g = ds.Graph("Lens")
    orange = g.maprange(g.math("SUBTRACT", g.y, g.math("ADD", -6.70, g.math("MULTIPLY", g.math("SUBTRACT", 4.60, g.z), 0.42))), -0.012, 0.012)
    color = g.mix(tones(g, "#d9dde4", "#f4f5f7", "#ffffff", "#ffffff"), "#ffab2e", orange)
    lens = shaded(g, color, 0.22, "#a8aebb", reach=0.2)

    red = plain("Red", ("#c01414", "#f0261f", "#ff4a3c", "#ff5548"), 0.28, "#a04848", reach=0.2)
    yellow = plain("Yellow", ("#dc9c00", "#ffc90a", "#ffd83a", "#ffe04a"), 0.38, "#b88a4a", reach=0.2)

    # ---- the cargo bay: ribbed floor, plain walls
    g = ds.Graph("Bay")
    ribs = g.math("ABSOLUTE", g.math("SUBTRACT", g.math("FRACT", g.math("MULTIPLY", g.x, 1.6)), 0.5))
    floor = g.maprange(g.nz, 0.8, 0.9)
    color = g.mix(tones(g, "#4b5667", "#566378", "#5f6d83", "#5f6d83"), "#465062", both(g, g.maprange(ribs, 0.10, 0.06), floor))
    bay = shaded(g, color, 0.7, "#5a6070", reach=1.6)
    well = plain("Well", ("#17181b", "#1d1e22", "#222429", "#222429"), 0.8, "#808080")
    mirror_glass = plain("MirrorGlass", ("#3b4d68", "#465b7a", "#5a7296", "#5a7296"), 0.15, "#70788a", reach=0.1)
    return [paint, glass, trim, lens, red, yellow, bay, well, mirror_glass]


def wheel_paints(ds):
    """Tyre and hub. No light from above is painted in, because the wheels turn."""
    out = []
    for name, color, line, rough, dark in (("Tyre", "#2b2d31", "#43454c", 0.72, "#606268"), ("Hub", "#9db0c8", "#ccd9ea", 0.32, "#62728c")):
        g = ds.Graph(name)
        tone = g.mix(color, line, g.math("MULTIPLY", g.edge(0.06), 0.6))
        ao = g.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 16
        ao.only_local = True
        ao.inputs["Distance"].default_value = 0.25
        shade = g.ramp(ao.outputs["AO"], [(0.0, dark), (0.75, "#ffffff"), (1.0, "#ffffff")])
        out.append(g.finish(g.mix(tone, shade, 1.0, "MULTIPLY"), rough))
    return out
