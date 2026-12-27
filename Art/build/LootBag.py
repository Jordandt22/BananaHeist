"""The loot bag on a monkey's back: a black barrel duffle with banana tips showing, WIDTH studs wide, and its shoulder strap.

    py -3 Art/kit/make.py LootBag [--bake]             # full: the meshes LootBag and Strap
    py -3 Art/kit/make.py LootBagEmpty [--bake]        # the same bag without bananas, slumped (Art/build/LootBagEmpty.py)

Measured from Vault/Reference Images/map/loot_bag.png. The pocket faces -Y here and away from the back in the game.
Sizes below are pixels of the sheet's front view at double size, from the middle of the barrel; K makes them studs.
The bag hangs slung over the left shoulder: WORN is its place on the 4.8 monkey (origin on the ground between the feet, front to -Y).
The strap is laid on that monkey's chest, so it only fits there: hide it when the bag is not worn. It fits the empty bag too.
"""
import math
import os

WIDTH = 4.0                                  # studs, over both ends
TEX_SIZE = 1024
STRAP_TEX = 512
PREVIEW_RES = (900, 560)
VIEWS = {"front": (0, -1, 0), "side": (1, 0, 0), "back": (0, 1, 0), "threequarter": (0.62, -1, 0.14)}

K = WIDTH / 1192
RY, RZ = 192, 175                            # half the barrel's depth and height
END, BOW = 576, 42                           # the piped rim: how far out its middle is, and how much its top leans in
BAND_X, BAND_W, BAND_T = 232, 43, 7          # the wide bands: place, half width, thickness
MOUTH_X, MOUTH_Y = 466, 100                  # half the size of the opening on top
ZIP = (-10, 49, 160)                         # the pocket's zip: middle (x, z) and half length

MONKEY = 4.8                                 # studs tall; the strap is laid on this body
WORN_AT, WORN_TURN = (0.05, 0.72, 2.05), 28   # nearest point of the barrel's middle to the back, and degrees the left end is higher
RING_X, RING_A = 338, 38                     # the strap's rings: how far out, and degrees above the middle on the side at the back
STRAP_W, STRAP_T = 0.25, 0.055               # studs
RING_TURN = {-1: 70, 1: 12}                  # degrees each ring is turned toward where the strap goes (-1: the shoulder's)

(CLOTH, TRIM, BAND, PEEL, TIP, METAL, INSIDE) = range(7)


def lean(c):
    """How far the rim leans in, from 0 at half height to 1 at top and bottom; c is the cosine of the angle round it."""
    return (1.02 - math.sqrt(c * c + 0.04)) / 0.82


def surface(z):
    """How far the barrel reaches out in y at height z."""
    return RY * math.sqrt(max(0.0, 1 - (z / RZ) ** 2))


def slump(x, y, z):
    """Where a point of the full barrel goes when nothing is in the bag: it hangs from the two rings, flat and in folds."""
    hang = RING_X / 574

    def edge(u):
        """The top edge: pulled up at the rings, sagging between them, drooping outside; the end at +x hangs lower when worn."""
        au = abs(u)
        if au < hang:
            return 205 - 130 * (1 - (au / hang) ** 2) ** 1.2
        return 205 - 134 * (1 + 0.18 * math.tanh(3 * u)) * ((au - hang) / (1 - hang)) ** 1.5

    u = max(-1.0, min(1.0, x / 574))
    au = abs(u)
    q = max(-1.0, min(1.0, z / RZ))
    v = (1 - q) / 2                                                  # 0 at the top edge, 1 at the bottom
    top = sum(edge(u + d) for d in (-0.10, -0.05, 0.0, 0.05, 0.10)) / 5 if au < 0.9 else edge(u)
    bottom = -178 + 34 * u * u - 6 * u ** 3 - 34 * math.exp(-((u - 0.42) / 0.30) ** 2)       # higher in the middle, over the tail
    half = 38 + 54 * v ** 1.4 * (1 - 0.35 * au ** 2)                 # half the thickness: pinched on top, slack below
    p = y / RY
    out = 0.5 - 0.5 * max(-1.0, min(1.0, p / max(math.sqrt(max(0.0, 1 - q * q)), 0.25)))   # 1 on the pocket's side, 0 at the back
    fade = max(0.0, 1 - au ** 3)
    swag = math.sin(2 * math.pi * (2.3 * v + 0.12 * math.sin(3.5 * u + 0.5) - 0.05)) * math.sin(math.pi * v) ** 0.6 * fade
    pull = math.exp(-((au - hang) / 0.10) ** 2) * math.sin(math.pi * v) * (1 - v)              # cloth bunched under each ring
    ny = 102 + p * half - out * (24 * swag + 20 * pull + 14 * v)
    nz = top + v * (bottom - top) + (z - q * RZ)
    nx = x * 0.975 + 24 * v * (1 - u * u) - math.copysign(40 * v * au ** 3, x)
    return (nx, ny, nz)


def worn(mid_z):
    """The bag's place on the monkey as a 4x4; mid_z is the height of the full bag's middle, in its own studs."""
    from mathutils import Matrix, Vector
    at = Vector(WORN_AT) + Vector((0, RY * K, 0))
    return (Matrix.Translation(at) @ Matrix.Rotation(math.radians(-WORN_TURN), 4, "Y") @ Matrix.Rotation(math.pi, 4, "Z")
            @ Matrix.Translation((0, 0, -mid_z)))


def build(out_dir, empty=False):
    import bmesh
    import bpy
    import dsart as ds  # inside build(): make.py loads this file outside Blender first
    from mathutils import Vector

    parts = []

    def grid(name, rows, mat, around=False, along=False):
        """A skin over rows of points; around closes each row, along joins the last row to the first."""
        bm = bmesh.new()
        vs = [[bm.verts.new(Vector(p) * K) for p in row] for row in rows]
        n, m = len(vs), len(vs[0])
        for i in range(n if along else n - 1):
            for j in range(m if around else m - 1):
                bm.faces.new((vs[i][j], vs[i][(j + 1) % m], vs[(i + 1) % n][(j + 1) % m], vs[(i + 1) % n][j])).material_index = mat
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        parts.append(o)
        return o

    def outward(o):
        """Turns a closed skin's faces outward."""
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(o.data)
        bm.free()
        return o

    def loft(name, rings, mats, start="flat", end="flat"):
        fix = lambda c: c if c is None or isinstance(c, str) else Vector(c) * K
        o = ds.loft(name, [[Vector(p) * K for p in r] for r in rings], mats, start=fix(start), end=fix(end))
        parts.append(o)
        return o

    def hoop(name, path, out, r, segs, mat, tall=None):
        """A closed round cord along a loop; out(p) points away from the loop's inside. tall: its size square to that."""
        tall = tall or r
        path = [Vector(p) for p in path]
        rows = []
        for i, p in enumerate(path):
            t = (path[(i + 1) % len(path)] - path[i - 1]).normalized()
            u = Vector(out(p))
            u = (u - t * u.dot(t)).normalized()
            v = t.cross(u)
            rows.append([p + u * (r * math.cos(2 * math.pi * k / segs)) + v * (tall * math.sin(2 * math.pi * k / segs)) for k in range(segs)])
        return outward(grid(name, rows, mat, around=True, along=True))

    def shape(p):
        return Vector(slump(*p)) if empty else Vector(p)

    def skin(x, a, raise_by=0.0, to=shape):
        """A point on the barrel's cloth: a is the angle round it (0 at +y, a quarter turn on top), raised off it by raise_by."""
        at = lambda dx, da: to((x + dx, RY * math.cos(a + da), RZ * math.sin(a + da)))
        n = (at(0, 0.03) - at(0, -0.03)).cross(at(4, 0) - at(-4, 0)).normalized()
        return at(0, 0) + n * raise_by

    front = lambda z: math.pi - math.asin(z / RZ)                    # the angle at height z on the pocket's side

    # ---------------------------------------------------------- barrel, with a hollow on top where the fruit sits
    def barrel(x, a, scale=1.0):
        y, z = RY * scale * math.cos(a), RZ * scale * math.sin(a)
        if z > 0 and not empty:
            d = (abs(x) / MOUTH_X) ** 4 + (abs(y) / MOUTH_Y) ** 2
            z -= 34 * max(0.0, 1 - d) ** 0.5
        return shape((x, y, z))

    stops = [(-574, 0.86), (-560, 0.945), (-535, 0.985), (-490, 1.0), (-440, 1.0), (-300, 1.0), (-100, 1.0)]
    if empty:
        stops = stops[:4] + [(x, 1.0) for x in range(-456, 0, 38)]
    stops += [(-x, s) for x, s in stops[::-1]]
    segs = 48
    outward(grid("Barrel", [[barrel(x - math.copysign(BOW, x) * lean(math.cos(2 * math.pi * k / segs)) * max(0.0, (abs(x) - 430) / 144),
                                    2 * math.pi * k / segs, s) for k in range(segs)] for x, s in stops], CLOTH, around=True))

    # ---------------------------------------------------------- ends: a thick piped rim and a softly domed disc
    for side in (-1, 1):
        def rim(a, scale, push=0.0):
            s = math.sin(a)
            p = shape((side * (END - BOW * scale * scale * lean(math.cos(a))), (RY - 17) * scale * math.cos(a), (RZ - 18) * scale * s))
            return p + Vector((side * push, 0, 0))
        turn = [2 * math.pi * k / 40 for k in range(40)]
        ring = [rim(a, 1.0) for a in turn]
        mid = sum(ring, Vector()) / len(ring)
        hoop("Rim", ring, lambda p: (0, p.y - mid.y, p.z - mid.z), 20, 8, TRIM)
        disc = [[rim(a, s, push) for a in turn[::2]] for s, push in ((0.97, -4), (0.80, 2), (0.45, 5))]
        loft("End", disc, [CLOTH] * 2, start=None, end=rim(0, 0.0, 8))
        if parts[-1].data.polygons[0].normal.x * side < 0:
            parts[-1].data.flip_normals()

    # ---------------------------------------------------------- bands under the barrel, handles over the top
    def strip(name, x, a0, a1, n, wide, thick, mat):
        """A flat band lying on the cloth, round the barrel from angle a0 to a1."""
        prof = ((-wide, -5), (-wide, thick - 3), (-wide + 4, thick), (wide - 4, thick), (wide, thick - 3), (wide, -5))
        rows = [[skin(x + b, a0 + (a1 - a0) * i / n, h) for b, h in prof] for i in range(n + 1)]
        o = grid(name, rows, mat)
        i = n // 2
        if (o.data.polygons[i * 5 + 2].normal).dot(skin(x, a0 + (a1 - a0) * (i + 0.5) / n, 10) - skin(x, a0 + (a1 - a0) * (i + 0.5) / n)) < 0:
            o.data.flip_normals()

    foot = math.asin(118 / RZ)
    for side in (-1, 1):
        strip("Band", side * BAND_X, math.pi - foot, 2 * math.pi + foot, 40 if empty else 22, BAND_W, BAND_T, BAND)

    half = [(-234, -(surface(104) + 6), 104), (-235, -152, 133), (-229, -147, 176), (-203, -124, 221), (-147, -82, 258), (-76, -43, 281)]
    arch = half + [(0, -27, 287)] + [(-x, y, z) for x, y, z in half[::-1]]

    def flopped(side):
        """The handles of the empty bag: the pocket's hangs down in front, the other leans over the top."""
        foot = [Vector(skin(s * (BAND_X + 2), front(118) if side < 0 else math.pi - front(118), 6)) for s in (-1, 1)]
        if side < 0:
            mid = [(-1.0, -12, -38), (-0.96, -26, -84), (-0.82, -36, -136), (-0.52, -42, -178)]
            low = (8, foot[0].y - 44, foot[0].z - 194)
        else:
            mid = [(-1.0, 5, 34), (-0.97, 2, 70), (-0.82, -20, 98), (-0.48, -48, 92)]
            low = (8, foot[0].y - 60, foot[0].z + 80)
        left = [foot[0]] + [Vector((f * BAND_X, foot[0].y + y, foot[0].z + z)) for f, y, z in mid]
        right = [foot[1]] + [Vector((-f * BAND_X, foot[1].y + y, foot[1].z + z)) for f, y, z in mid]
        return left + [Vector(low)] + right[::-1]

    for side in (-1, 1):                     # -1: the pocket's side
        path = ds.spline(flopped(side) if empty else [Vector((x, y * -side, z)) for x, y, z in arch], 3)
        rows = []
        for i, p in enumerate(path):
            t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            u = Vector((0, p.y, max(0.0, p.z - 110)))
            if empty:
                u = p - shape((p.x, 0, 0.0))
                u = Vector((0, -1, 0)) if side < 0 else Vector((0, u.y, max(0.0, u.z - 90) * 1.5))
            u = (u - t * u.dot(t)).normalized()
            b = t.cross(u)
            k = min(1.0, max(0.0, (min(i, len(path) - 1 - i) - 1.8) / 4.5))      # 0 at the flat foot, 1 on the round part
            k = k * k * (3 - 2 * k)
            wide, thick = 41 + (23.5 - 41) * k, 13 + (23.5 - 13) * k
            soft = 0.62 + 0.38 * k
            ring = []
            for j in range(8):
                a = 2 * math.pi * (j + 0.5) / 8
                q = p + u * (thick * math.copysign(abs(math.sin(a)) ** soft, math.sin(a))) + b * (wide * math.copysign(abs(math.cos(a)) ** soft, math.cos(a)))
                ring.append(q)
            rows.append(ring)
        loft("Handle", rows, [TRIM] * (len(rows) - 1))

    # ---------------------------------------------------------- the opening's rolled edge, and the fruit
    lip = []
    for i in range(56):
        a = 2 * math.pi * i / 56
        c, s = math.cos(a), math.sin(a)
        x, y = MOUTH_X * math.copysign(abs(c) ** 0.55, c), MOUTH_Y * math.copysign(abs(s) ** 0.8, s)
        if empty:                            # shut, but for a gap where the cloth sags
            top = shape((x * 0.94, 0, RZ))
            lip.append((top.x, top.y + (13 + 9 * abs(c * c - 1) + 5 * math.sin(3 * x / 100)) * math.copysign(abs(s) ** 0.5, s), top.z + 3))
        else:
            lip.append((x, y, 150 + 10 * abs(c) ** 5))
    hoop("Lip", lip, lambda p: (p.x / MOUTH_X ** 2, (p.y - (shape((p.x, 0, RZ)).y if empty else 0)) / MOUTH_Y ** 2, 0), 12, 8, CLOTH, tall=20 if empty else 26)
    if empty:
        rows = [[shape((x, 0, RZ)) + Vector((0, y, 6)) for y in (-16, 16)] for x in range(-440, 441, 40)]
        o = grid("Gap", rows, INSIDE)
        if o.data.polygons[0].normal.z < 0:
            o.data.flip_normals()

    def banana(name, y, turn, line):
        """line: (x, z, radius) from the brown tip on; the tip's end is round."""
        pts = [Vector((x, y + turn * (x - line[0][0]), z)) for x, z, r in line]
        rings, mats = [], []
        for i, (p, (_, _, r)) in enumerate(zip(pts, line)):
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            u = Vector((0, 1, 0))
            u = (u - t * u.dot(t)).normalized()
            v = t.cross(u)
            around = lambda c, q: [c + u * (q * math.cos(2 * math.pi * k / 14)) + v * (q * math.sin(2 * math.pi * k / 14)) for k in range(14)]
            if i == 0:
                for d in (74, 50, 25):
                    rings.append(around(p - t * (r * math.sin(math.radians(d))), r * math.cos(math.radians(d))))
                end = p - t * r
            rings.append(around(p, r))
        mats = [TIP] * 4 + [PEEL] * (len(rings) - 5)
        loft(name, rings, mats, start=end, end=None)

    long = [(-362, 222, 37), (-343, 198, 43), (-316, 168, 50), (-268, 138, 56), (-195, 122, 60), (-110, 112, 58), (-50, 82, 48)]
    if not empty:
        banana("BananaLeft", 42, 0.0, long)
        banana("BananaRight", 40, 0.0, [(-x, z, r) for x, z, r in long])
        banana("BananaMiddle", -42, 0.0, [(-52, 224, 38), (-32, 201, 45), (-3, 172, 52), (48, 142, 58), (125, 122, 60), (190, 108, 56), (240, 78, 46)])

    # ---------------------------------------------------------- the pocket's zip and its pull
    x0, z0, half_l = ZIP
    rows = []
    for f in (-1.0, -0.99, -0.96, -0.915, -0.6, -0.2, 0.2, 0.6, 0.915, 0.96, 0.99, 1.0):
        x = x0 + f * half_l
        r = 13 * math.sqrt(max(0.0, 1 - max(0.0, abs(f) * half_l - (half_l - 13)) ** 2 / 169)) + 0.4
        rows.append([skin(x, front(z0 + r * c), -3 + (10 if 0 < k < 4 else 0) * min(1, r / 13))
                     for k, c in enumerate((-1, -0.75, 0, 0.75, 1))])
    o = grid("Zip", rows, TRIM)
    if sum(p.normal.y for p in o.data.polygons) > 0:
        o.data.flip_normals()

    def blob(name, outline, y_mid, thick, follow=False):
        """A soft flat shape seen from the front: outline is (x, z), given at its widest."""
        c = Vector((sum(p[0] for p in outline) / len(outline), sum(p[1] for p in outline) / len(outline)))
        rings = []
        for k, d in ((0.72, -1.0), (0.94, -0.72), (1.0, 0.0), (0.94, 0.72)):
            ring = []
            for x, z in outline:
                q = c + (Vector((x, z)) - c) * k
                if empty:                        # flat on the folds, not crumpled with them
                    at, a = c.copy(), front(c.y)
                    n = (skin(at.x, a, 10) - skin(at.x, a)) / 10
                    down = (skin(at.x, a + 0.15) - skin(at.x, a - 0.15)).normalized()
                    along = n.cross(down).normalized()
                    along *= math.copysign(1, along.x)
                    ring.append(skin(at.x, a, y_mid + (14 if follow else 4) - d * thick) + along * (q.x - at.x) + down * (at.y - q.y))
                else:
                    ring.append((q.x, -(surface(q.y) if follow else surface(z0)) - y_mid + d * thick, q.y))
            rings.append(ring)
        outward(loft(name, rings, [METAL] * 3, start="flat", end=None))

    blob("Slider", [(-157 + 25 * math.cos(a), 50 + 15 * math.sin(a)) for a in (2 * math.pi * k / 10 for k in range(10))], 7, 8)
    drop = []
    for k in range(16):
        a = 2 * math.pi * k / 16
        s = math.sin(a)
        c = math.cos(a)
        drop.append((-160 + math.copysign(abs(c) ** (0.55 if s > 0 else 1.0), c) * (29 - 18 * max(0.0, s) ** 0.9), -12 + (62 if s > 0 else 38) * s))
    blob("Pull", drop, 12, 7, follow=True)

    # ---------------------------------------------------------- two metal rings on tabs, where the strap is fastened
    up = math.radians(RING_A)
    rings = {}
    for side in (-1, 1):
        x = side * RING_X
        strip("Tab", x * (1.03 if empty else 1), up - 0.42, up + 0.06, 5, 24, 9, BAND)
        near = skin(x * (1.03 if empty else 1), up + 0.12, 16)
        c = skin(x, up + 0.12, 16, to=Vector)              # the full bag's place, for both bags: they share the strap
        n = (skin(x, up, 10) - skin(x, up)).normalized()
        print(f"[make] ring {side} is {(near - c).length * K:.3f} studs off the cloth's own place")
        t = (skin(x, up + 0.1) - skin(x, up - 0.1)).normalized()
        flat = t.cross(n)
        spin = math.radians(RING_TURN[side]) * side
        wide, slim = flat * math.cos(spin) + t * math.sin(spin), t * math.cos(spin) - flat * math.sin(spin)
        loop = [c + wide * (40 * math.copysign(abs(math.cos(b)) ** 0.7, math.cos(b))) + slim * (21 * math.sin(b)) for b in (2 * math.pi * i / 20 for i in range(20))]
        hoop("Ring", loop, lambda p: p - c, 7, 6, METAL)
        rings[side] = (c * K, wide)

    for o in parts:
        print(f"[make] {o.name}: {ds.tris(o)} triangles")
    mats = materials(ds, empty)
    for o in parts:                              # joining keeps each face's slot only if every part has the slots
        ds.set_materials(o, mats)
    bag = ds.join(parts, "LootBagEmpty" if empty else "LootBag")
    ds.smooth(bag, 50)

    def detail(face):
        c, m = face.center, face.material_index
        if m == METAL:
            return 1.5
        if m == TIP:
            return 1.2
        if m == PEEL:
            return 1.1
        if m == CLOTH and c.y < 0 and abs(c.x) < 212 * K and abs(c.z) < 120 * K:
            return 1.15                          # the pocket
        return 0.95

    ds.unwrap_weighted(bag, detail, size=TEX_SIZE)
    if empty:
        return bag
    return [bag, make_strap(ds, bag, rings, mats)]


def make_strap(ds, bag, rings, mats):
    """The shoulder strap, laid over the monkey's left shoulder and across its chest, in the bag's own space."""
    import bpy
    from mathutils import Matrix, Vector
    from mathutils.bvhtree import BVHTree

    # the monkey's torso, from its finished file
    art = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(art, "out", "Monkey", "rig", "Monkey_R15.glb"))
    new = [o for o in bpy.data.objects if o not in before]
    tall = max((o.matrix_world @ v.co).z for o in new if o.type == "MESH" and o.name.startswith("Head") for v in o.data.vertices)
    vs, fs = [], []
    for o in new:
        if o.type == "MESH" and o.name.startswith(("UpperTorso", "LowerTorso")):
            at = len(vs)
            vs += [o.matrix_world @ v.co * (MONKEY / tall) for v in o.data.vertices]
            fs += [tuple(i + at for i in p.vertices) for p in o.data.polygons]
    for o in new:
        bpy.data.objects.remove(o, do_unlink=True)
    torso = BVHTree.FromPolygons(vs, fs)

    lo, hi = ds.bounds(bag)
    place = worn((lo.z + hi.z) / 2)
    mid = Vector((0, -0.05, 2.1))
    a, b = place @ rings[-1][0], place @ rings[1][0]      # the left shoulder's ring, the right hip's
    print(f"[make] rings on the monkey: {tuple(round(v, 3) for v in a)} and {tuple(round(v, 3) for v in b)}")
    points = [a, (0.60, 0.42, 2.74), (0.42, 0.05, 2.80), (0.27, -0.40, 2.45), (-0.08, -0.62, 2.03), (-0.46, -0.50, 1.66), (-0.70, -0.02, 1.44), (-0.80, 0.42, 1.34), b]
    path = ds.spline([Vector(p) for p in points], 8)
    gap = STRAP_T * 0.5 + 0.004

    def hug(p):
        co, no, _, far = torso.find_nearest(p)
        inside = (p - co).dot(no) < 0
        return (co + no * gap, no) if (inside or far < 0.17) and p.y < 0.40 else (p, None)

    line = [hug(p) for p in path]
    pts = [p for p, _ in line]
    for _ in range(6):
        pts = [pts[0]] + [pts[i - 1] * 0.25 + pts[i] * 0.5 + pts[i + 1] * 0.25 for i in range(1, len(pts) - 1)] + [pts[-1]]
        for i in range(1, len(pts) - 1):
            co, no, _, far = torso.find_nearest(pts[i])
            if (pts[i] - co).dot(no) < gap:
                pts[i] = co + no * gap
    normals = []
    for p in pts:
        co, no, _, far = torso.find_nearest(p)
        normals.append(no.lerp((p - mid).normalized(), min(1.0, far / 0.35)))
    for _ in range(4):
        normals = [normals[0]] + [(normals[i - 1] + normals[i] * 2 + normals[i + 1]).normalized() for i in range(1, len(pts) - 1)] + [normals[-1]]

    for order, side in ((range(12), -1), (range(len(pts) - 1, len(pts) - 13, -1), 1)):      # flat through each ring
        wide = place.to_3x3() @ rings[side][1]
        for step, i in enumerate(order):
            go = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            n = wide.cross(go).normalized()
            n *= math.copysign(1, n.dot(normals[order[11]]))
            k = step / 11
            normals[i] = n.lerp(normals[i], k * k * (3 - 2 * k)).normalized()

    w, t = STRAP_W / 2, STRAP_T / 2

    def profile(i):
        k = min(1.0, 0.55 + 0.45 * min(i, len(pts) - 1 - i) / 4)     # narrower where it goes through the rings
        return [(-t, -w * k), (t * 0.6, -w * k), (t, -w * k + 0.02), (t, w * k - 0.02), (t * 0.6, w * k), (-t, w * k)]
    parts = [ds.sweep("Strap", pts, normals, profile, [BAND] * (len(pts) - 1))]

    # the buckle on the chest: a metal frame round the strap, with a bar across
    i = min(range(len(pts)), key=lambda j: (pts[j] - Vector((0.16, -0.5, 2.3))).length)
    along = (pts[i + 1] - pts[i - 1]).normalized()
    n = (normals[i] - along * normals[i].dot(along)).normalized()
    across = along.cross(n)
    c = pts[i] + n * (t + 0.012)
    frame = []
    for j in range(20):
        g = 2 * math.pi * j / 20
        sq = lambda v: math.copysign(abs(v) ** 0.45, v)
        frame.append(c + across * ((w + 0.035) * sq(math.cos(g))) + along * (0.115 * sq(math.sin(g))))
    parts.append(ds.sweep("Buckle", frame + frame[:1], lambda p: n, [(0.028 * math.cos(q), 0.028 * math.sin(q)) for q in (2 * math.pi * k / 6 for k in range(6))],
                          [METAL] * 20, start=None, end=None))
    parts.append(ds.sweep("Bar", [c - across * (w + 0.03), c + across * (w + 0.03)], lambda p: n,
                          [(0.026 * math.cos(q), 0.030 * math.sin(q)) for q in (2 * math.pi * k / 6 for k in range(6))], [METAL]))
    for o in parts:
        ds.set_materials(o, mats)
    strap = ds.join(parts, "Strap")
    strap.data.transform(place.inverted())
    ds.smooth(strap, 40)
    ds.unwrap_weighted(strap, lambda f: 1.0, size=STRAP_TEX)
    strap["tex_size"] = STRAP_TEX
    return strap


def materials(ds, empty=False):
    """Flat colours with a soft painted shadow where shapes meet, in slot order."""
    def shaded(g, color, rough, shade, reach):
        ao = g.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 16
        ao.inputs["Distance"].default_value = reach * WIDTH / 1.685       # the numbers were set on a bag 1.685 wide
        dark = g.ramp(ao.outputs["AO"], [(0.0, "#ffffff"), (0.03, "#ffffff"), (0.12, shade), (1.0, "#ffffff")])
        return g.finish(g.mix(color, dark, 1.0, "MULTIPLY"), rough)

    def flat(name, color, rough, shade, reach=0.05):
        return shaded(ds.Graph(name), color, rough, shade, reach)

    cloth = ds.Graph("Cloth")
    front = cloth.math("LESS_THAN", cloth.y, 0.0)
    # the seam round the zip
    x0, z0, half_l = (v * K for v in ZIP)
    ax = cloth.math("MAXIMUM", cloth.math("SUBTRACT", cloth.math("ABSOLUTE", cloth.math("SUBTRACT", cloth.x, x0)), half_l - 13 * K), 0.0)
    az = cloth.math("SUBTRACT", cloth.z, z0)
    far = cloth.math("SQRT", cloth.math("ADD", cloth.math("MULTIPLY", ax, ax), cloth.math("MULTIPLY", az, az)))
    seam = cloth.math("MULTIPLY", cloth.maprange(cloth.math("ABSOLUTE", cloth.math("SUBTRACT", far, 17 * K)), 6.5 * K, 1.5 * K), front)
    # a small crease in the cloth near each end, front and back, with a little light on the fold below it
    def fold(down, half_x, half_z):
        out_x = cloth.math("SUBTRACT", cloth.math("ABSOLUTE", cloth.x), 445 * K)
        px = cloth.math("DIVIDE", out_x, half_x * K)
        pz = cloth.math("DIVIDE", cloth.math("ADD", cloth.math("SUBTRACT", cloth.z, (12 - down) * K), cloth.math("MULTIPLY", out_x, 0.16)), half_z * K)
        return cloth.maprange(cloth.math("ADD", cloth.math("MULTIPLY", px, px), cloth.math("MULTIPLY", pz, pz)), 1.0, 0.1)
    tone = cloth.mix("#18181a", "#2c2c30", cloth.math("MULTIPLY", fold(17, 62, 16), 0.8))
    tone = cloth.mix(tone, "#050506", cloth.math("MAXIMUM", seam, fold(0, 46, 9)))
    if empty:                                # light from above painted on the folds, or they do not show in black cloth
        tone = cloth.mix("#0f0f11", "#3a3a40", cloth.maprange(cloth.nz, -0.55, 0.75))
    shaded(cloth, tone, 0.88, "#707074", 0.05)

    return [cloth.mat, flat("Trim", "#202023", 0.85, "#78787c"), flat("Band", "#37373b", 0.88, "#808084"),
            flat("Peel", "#ffd000", 0.55, "#e0a83c"), flat("Tip", "#74320a", 0.70, "#c0a488"),
            flat("Metal", "#b4b5b9", 0.35, "#8c8c92", 0.03), flat("Inside", "#141416", 0.90, "#ffffff")]
