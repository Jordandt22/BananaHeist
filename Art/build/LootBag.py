"""The loot bag on a monkey's back: a small black barrel duffle with banana tips showing, 1.7 wide, 0.7 high, 0.6 deep.

    py -3 Art/kit/make.py LootBag [--bake]

Measured from Vault/Reference Images/map/loot_bag.png. One mesh, because the game rests the PrimaryPart's depth against
the back. The pocket faces -Y here and must face away from the back in the game: turn the pivot half round there.
Sizes below are pixels of the sheet's front view at double size, from the middle of the barrel; K makes them studs.
The bag must stay within 1.8 wide, 0.7 high and 1.3 deep (the space between the monkey's head and tail).
"""
import math

TEX_SIZE = 512
PREVIEW_RES = (900, 560)
VIEWS = {"front": (0, -1, 0), "side": (1, 0, 0), "back": (0, 1, 0), "threequarter": (0.62, -1, 0.14)}

K = 0.697 / 493
RY, RZ = 192, 175                            # half the barrel's depth and height
END, BOW = 576, 42                           # the piped rim: how far out its middle is, and how much its top leans in
BAND_X, BAND_W, BAND_T = 232, 43, 7          # the wide bands: place, half width, thickness
MOUTH_X, MOUTH_Y = 466, 100                  # half the size of the opening on top
ZIP = (-10, 49, 160)                         # the pocket's zip: middle (x, z) and half length

(CLOTH, TRIM, BAND, PEEL, TIP, METAL, INSIDE) = range(7)


def lean(c):
    """How far the rim leans in, from 0 at half height to 1 at top and bottom; c is the cosine of the angle round it."""
    return (1.02 - math.sqrt(c * c + 0.04)) / 0.82


def surface(z):
    """How far the barrel reaches out in y at height z."""
    return RY * math.sqrt(max(0.0, 1 - (z / RZ) ** 2))


def build(out_dir):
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

    # ---------------------------------------------------------- barrel, with a hollow on top where the fruit sits
    def barrel(x, a, scale=1.0):
        y, z = RY * scale * math.cos(a), RZ * scale * math.sin(a)
        if z > 0:
            d = (abs(x) / MOUTH_X) ** 4 + (abs(y) / MOUTH_Y) ** 2
            z -= 34 * max(0.0, 1 - d) ** 0.5
        return (x, y, z)

    stops = [(-574, 0.86), (-560, 0.945), (-535, 0.985), (-490, 1.0), (-440, 1.0), (-300, 1.0), (-100, 1.0)]
    stops += [(-x, s) for x, s in stops[::-1]]
    segs = 36
    outward(grid("Barrel", [[barrel(x - math.copysign(BOW, x) * lean(math.cos(2 * math.pi * k / segs)) * max(0.0, (abs(x) - 430) / 144),
                                    2 * math.pi * k / segs, s) for k in range(segs)] for x, s in stops], CLOTH, around=True))

    # ---------------------------------------------------------- ends: a thick piped rim and a softly domed disc
    for side in (-1, 1):
        def rim(a, scale, push=0.0):
            s = math.sin(a) * scale
            return (side * (END - BOW * scale * scale * lean(math.cos(a)) + push), (RY - 17) * scale * math.cos(a), (RZ - 18) * scale * s)
        turn = [2 * math.pi * k / 32 for k in range(32)]
        hoop("Rim", [rim(a, 1.0) for a in turn], lambda p: (0, p.y, p.z), 20, 8, TRIM)
        disc = [[rim(a, s, push) for a in turn[::2]] for s, push in ((0.97, -4), (0.80, 2), (0.45, 5))]
        loft("End", disc, [CLOTH] * 2, start=None, end=(side * (END + 8), 0, 0))
        if parts[-1].data.polygons[0].normal.x * side < 0:
            parts[-1].data.flip_normals()

    # ---------------------------------------------------------- bands under the barrel, handles over the top
    foot = math.asin(118 / RZ)
    for side in (-1, 1):
        rows = []
        n = 22
        for i in range(n + 1):
            a = math.pi - foot + (math.pi + 2 * foot) * i / n
            c, s = math.cos(a), math.sin(a)
            u = Vector((0, c / RY, s / RZ)).normalized()
            p = Vector((side * BAND_X, RY * c, RZ * s))
            w = BAND_W
            prof = ((-w, -5), (-w, BAND_T - 3), (-w + 4, BAND_T), (w - 4, BAND_T), (w, BAND_T - 3), (w, -5))
            rows.append([p + Vector((b, 0, 0)) + u * h for b, h in prof])
        o = grid("Band", rows, BAND)
        bm = bmesh.new()
        bm.from_mesh(o.data)
        if sum(f.normal.dot(Vector((0, f.calc_center_median().y, f.calc_center_median().z))) for f in bm.faces) < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bm.to_mesh(o.data)
        bm.free()

    half = [(-234, -(surface(104) + 6), 104), (-235, -152, 133), (-229, -147, 176), (-203, -124, 221), (-147, -82, 258), (-76, -43, 281)]
    path = [Vector(p) for p in half + [(0, -27, 287)] + [(-x, y, z) for x, y, z in half[::-1]]]
    path = ds.spline(path, 3)
    for side in (-1, 1):
        rows = []
        for i, p in enumerate(path):
            t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            u = Vector((0, p.y, max(0.0, p.z - 110)))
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
                ring.append((q.x, q.y * -side, q.z))
            rows.append(ring)
        loft("Handle", rows, [TRIM] * (len(rows) - 1))

    # ---------------------------------------------------------- the opening's rolled edge, and the fruit
    lip = []
    for i in range(36):
        a = 2 * math.pi * i / 36
        c, s = math.cos(a), math.sin(a)
        x, y = MOUTH_X * math.copysign(abs(c) ** 0.55, c), MOUTH_Y * math.copysign(abs(s) ** 0.8, s)
        lip.append((x, y, 150 + 10 * abs(c) ** 5))
    hoop("Lip", lip, lambda p: (p.x / MOUTH_X ** 2, p.y / MOUTH_Y ** 2, 0), 12, 8, CLOTH, tall=26)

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
    banana("BananaLeft", 42, 0.0, long)
    banana("BananaRight", 40, 0.0, [(-x, z, r) for x, z, r in long])
    banana("BananaMiddle", -42, 0.0, [(-52, 224, 38), (-32, 201, 45), (-3, 172, 52), (48, 142, 58), (125, 122, 60), (190, 108, 56), (240, 78, 46)])

    # ---------------------------------------------------------- the pocket's zip and its pull
    x0, z0, half_l = ZIP
    rows = []
    for f in (-1.0, -0.99, -0.96, -0.915, -0.6, -0.2, 0.2, 0.6, 0.915, 0.96, 0.99, 1.0):
        x = x0 + f * half_l
        r = 13 * math.sqrt(max(0.0, 1 - max(0.0, abs(f) * half_l - (half_l - 13)) ** 2 / 169)) + 0.4
        rows.append([(x, -(surface(z0 + r * c) - 3 + (10 if 0 < k < 4 else 0) * min(1, r / 13)), z0 + r * c)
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

    for o in parts:
        print(f"[make] {o.name}: {ds.tris(o)} triangles")
    mats = materials(ds)
    for o in parts:                              # joining keeps each face's slot only if every part has the slots
        ds.set_materials(o, mats)
    bag = ds.join(parts, "LootBag")
    ds.smooth(bag, 50)

    def detail(face):
        c, m = face.center, face.material_index
        if m == METAL:
            return 1.5
        if m == TIP:
            return 1.2
        if m == PEEL:
            return 1.1
        if m == CLOTH and c.y < 0 and abs(c.x) < 0.30 and abs(c.z) < 0.17:
            return 1.15                          # the pocket
        return 0.95

    ds.unwrap_weighted(bag, detail, size=TEX_SIZE)
    return bag


def materials(ds):
    """Flat colours with a soft painted shadow where shapes meet, in slot order."""
    def shaded(g, color, rough, shade, reach):
        ao = g.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 16
        ao.inputs["Distance"].default_value = reach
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
    shaded(cloth, tone, 0.88, "#707074", 0.05)

    return [cloth.mat, flat("Trim", "#202023", 0.85, "#78787c"), flat("Band", "#37373b", 0.88, "#808084"),
            flat("Peel", "#ffd000", 0.55, "#e0a83c"), flat("Tip", "#74320a", 0.70, "#c0a488"),
            flat("Metal", "#b4b5b9", 0.35, "#8c8c92", 0.03), flat("Inside", "#141416", 0.90, "#ffffff")]
