"""The banana peel a player drops on the floor: four thick droopy petals in a cross and a bent brown stem, 2.2 studs
across and about 1 stud high.

    py -3 Art/kit/make.py BananaPeel [--bake]
    py -3 Art/build/BananaPeel.py               after a bake: fills the texture's empty space

Measured from Vault/Reference Images/map/banana_peel.png. One mesh, because the game needs a PrimaryPart as high as the
whole peel with the pivot in its middle. The petals lie along x and y; the stem leans to +x and +y. It stands on z = 0.
A petal is described by its distance r from the middle and its distance v from its own middle line.
"""
import math

TEX_SIZE = 512
PREVIEW_RES = (800, 800)
VIEWS = {"front": (1, -1, 0.13), "side": (0, -1, 0.09), "end": (0, -0.0004, 1), "threequarter": (0.84, -1, 0.50)}

TIP = 1.10                                       # how far a petal reaches
ROUND = 0.84                                     # from here on its end is rounded off
TOP = [(0, 0.690), (0.110, 0.690), (0.157, 0.655), (0.215, 0.571), (0.299, 0.424), (0.404, 0.309), (0.508, 0.247),
       (0.634, 0.212), (0.759, 0.215), (0.864, 0.248), (0.950, 0.290), (1.030, 0.322), (1.100, 0.335)]
UNDER = [(0, 0.330), (0.150, 0.290), (0.240, 0.220), (0.320, 0.130), (0.420, 0.050), (0.500, 0.008), (0.580, 0.0), (1.100, 0.0)]
HALF = [(0, 0.150), (0.150, 0.180), (0.280, 0.208), (0.400, 0.224), (0.550, 0.256), (0.700, 0.288), (0.790, 0.296), (0.870, 0.290), (0.950, 0.274), (1.020, 0.250), (1.100, 0.215)]
SIDE = [(0, 0.180), (0.200, 0.140), (0.300, 0.094), (0.400, 0.080), (0.500, 0.080), (0.620, 0.095), (0.760, 0.108), (0.864, 0.124), (0.950, 0.145), (1.100, 0.168)]      # height of a petal's two sides
SKIN = [(0.480, 0.000), (0.600, 0.014), (0.700, 0.046), (0.800, 0.094), (0.900, 0.146), (0.980, 0.182), (1.040, 0.197), (1.100, 0.195)]     # below this height a petal is cream
STEM = [((0.000, 0.640), 0.106), ((0.010, 0.740), 0.106), ((0.050, 0.815), 0.100), ((0.104, 0.885), 0.095), ((0.172, 0.948), 0.093)]
STEM_WAY = math.radians(47)                      # which way it leans, seen from above

(PEEL, BROWN, CUT) = range(3)
UP, DOWN = 10, 8                                 # edges round a petal: over its top, and under it
OVER = (0.222, 0.195, 0.174, 0.155, 0.132, 0.075)   # rings from the petals up over the shoulder; the last one is inside the stem
RINGS = (0.31, 0.37, 0.43, 0.49, 0.55, 0.61, 0.67, 0.73, 0.79, 0.85, 0.905, 0.955, 1.0, 1.04, 1.07, 1.09)


def skin_mesh(field, top, under, half, sides):
    """The peel as four petals of rings that meet in the middle: over them the shoulder, under them the hollow. A rough
    net first, then every point is evened out along the surface and put back on it."""
    import bmesh
    import bpy
    import numpy as np
    from mathutils import Vector

    points, faces, below_ = [], [], []             # below_: 1 on the underside, -1 on top, 0 at the sides

    def add(q, under_=-1.0):
        points.append([float(c) for c in q])
        below_.append(float(under_))
        return len(points) - 1

    def meets(x, y, down):
        """The height of the surface at (x, y), seen from above or from below."""
        z = np.linspace(0.85, 0.0, 860) if down else np.linspace(0.0, 0.85, 860)
        inside = field(np.stack([np.full(860, x), np.full(860, y), z], 1)) < 0
        return z[np.argmax(inside)]

    diag = lambda k: math.radians(45 + 90 * k)
    corner = [add((0.31 * math.cos(diag(k)), 0.31 * math.sin(diag(k)), 0.16), 0) for k in range(4)]                  # where two petals part
    below = (0.17, 0.09)
    over_c = [[add((q * math.cos(diag(k)), q * math.sin(diag(k)), meets(q * math.cos(diag(k)), q * math.sin(diag(k)), True))) for q in (0.262, 0.215, 0.183, 0.158, 0.132, 0.075)] for k in range(4)]
    below_c = [[add((q * math.cos(diag(k)), q * math.sin(diag(k)), meets(q * math.cos(diag(k)), q * math.sin(diag(k)), False)), 1) for q in (0.20, 0.10)] for k in range(4)]
    centre = add((0, 0, meets(0, 0, False)), 1)
    for k in range(4):
        c, s = round(math.cos(math.pi / 2 * k)), round(math.sin(math.pi / 2 * k))
        place = lambda r, v, z: (r * c - v * s, r * s + v * c, z)
        first, last = corner[k], corner[k - 1]                                    # at +v and at -v
        rings = []
        for r in RINGS:
            f = max(0.0, 1 - max(0.0, (r - ROUND) / (TIP - ROUND)) ** 2.35) ** (1 / 2.35)
            w, h, m, e = float(half(r)), float(top(r) - under(r)) / 2, float(top(r) + under(r)) / 2, float(sides(r))
            ring = []
            for j in range(UP + DOWN):
                a = math.pi * j / UP if j <= UP else math.pi + math.pi * (j - UP) / DOWN
                ring.append(add(place(r, w * f * math.cos(a), m + (e - m) * (f * math.cos(a)) ** 2 + h * f * math.sin(a)), -math.sin(a)))
            rings.append(ring)
        n = UP + DOWN
        for a, b in zip(rings, rings[1:]):
            faces.extend((a[j], b[j], b[(j + 1) % n], a[(j + 1) % n]) for j in range(n))
        tip = add(place(TIP, 0, (top(TIP) + under(TIP)) / 2), 0)
        faces.extend((rings[-1][j], tip, rings[-1][(j + 1) % n]) for j in range(n))
        # over the top, to the ring under the stem
        rows = [rings[0][:UP + 1], [first] + [None] * (UP - 1) + [last]] + [[over_c[k][i]] + [None] * (UP - 1) + [over_c[k - 1][i]] for i in range(len(OVER))]
        for i, row in enumerate(rows[1:]):
            q = (0.262, *OVER)[i]
            for j in range(1, UP):
                a = math.radians(45 - 90 * j / UP)
                r, v = q * math.cos(a), q * math.sin(a)
                x, y, _ = place(r, v, 0)
                row[j] = add((x, y, meets(x, y, True)))
        for a, b in zip(rows, rows[1:]):
            faces.extend((b[j], a[j], a[j + 1], b[j + 1]) for j in range(UP))
        # and under it, to the middle of the hollow
        rows = [rings[0][UP:] + [rings[0][0]], [last] + [None] * (DOWN - 1) + [first]] + [[below_c[k - 1][i]] + [None] * (DOWN - 1) + [below_c[k][i]] for i in range(2)]
        for i, row in enumerate(rows[1:]):
            q = (0.25, *below)[i]
            for j in range(1, DOWN):
                a = math.radians(-45 + 90 * j / DOWN)
                x, y, _ = place(q * math.cos(a), q * math.sin(a), 0)
                row[j] = add((x, y, meets(x, y, False)), 1)
        for a, b in zip(rows, rows[1:]):
            faces.extend((b[j], a[j], a[j + 1], b[j + 1]) for j in range(DOWN))
        faces.extend((centre, rows[-1][j], rows[-1][j + 1]) for j in range(DOWN))
    me = bpy.data.meshes.new("Peel")
    me.from_pydata(points, [], faces)
    obj = bpy.data.objects.new("Peel", me)
    bpy.context.scene.collection.objects.link(obj)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    hold = [v.is_boundary for v in bm.verts]
    for v, q in zip(bm.verts, field.project([v.co[:] for v in bm.verts], 6)):
        v.co = Vector(q)
    for _ in range(14):
        bm.normal_update()
        new = []
        for v, h in zip(bm.verts, hold):
            d = sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) - v.co
            new.append(v.co + (d - v.normal * d.dot(v.normal)) * (0.0 if h else 0.35))
        for v, q in zip(bm.verts, field.project([p[:] for p in new], 3)):
            v.co = Vector(q)
    off = np.abs(field(np.array([f.calc_center_median()[:] for f in bm.faces])))
    print(f"[make] peel: {len(bm.verts)} points, faces off the true shape by {off.mean():.4f}, worst {off.max():.4f} studs; "
          f"folded {sum(1 for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > 1.75)}")
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > 1.75:
            print("[make] fold at", [round(c, 3) for c in (e.verts[0].co + e.verts[1].co) / 2], round(math.degrees(e.calc_face_angle(0))))
    print("[make] open edges:", sorted({round(math.hypot(*v.co[:2]), 3) for e in bm.edges if e.is_boundary for v in e.verts}), "from the middle")
    bm.to_mesh(me)
    bm.free()
    a = me.attributes.new("below", "FLOAT", "POINT")
    a.data.foreach_set("value", below_)
    return obj


def build(out_dir):
    import bpy
    import numpy as np
    from mathutils import Vector

    import dsart as ds
    import sdfmesh as sm
    from human import Field, pchip, smax, smin

    top, under, half, sides = (pchip(*zip(*t)) for t in (TOP, UNDER, HALF, SIDE))

    def petal(r, v, z):
        """A cushion with a rounded end; near the middle it arches over the floor and its sides hang lower."""
        at = np.clip(r, 0, TIP)
        zt, zb, w = top(at), under(at), half(at)
        h, mid = (zt - zb) / 2, (zt + zb) / 2
        mid = mid + (sides(at) - mid) * np.clip(v / w, -1.3, 1.3) ** 2
        fade = np.clip((r - 0.10) / 0.12, 0, 1) * np.clip((0.86 - r) / 0.30, 0, 1)
        groove = 0.022 * fade * np.exp(-(v / 0.055) ** 2) * np.clip((z - mid) / 0.05, 0, 1)
        end = np.clip((r - ROUND) / (TIP - ROUND), 0, None)
        section = (np.abs(v / w) ** 2.3 + np.abs((z - mid) / h) ** 2.3) ** (2.35 / 2.3)
        size = np.maximum(section + end ** 2.35, 1e-6) ** (1 / 2.35)
        return (size - 1) * np.minimum(w, h) * 0.9 + groove

    def neck(P):
        """The round shoulder under the stem."""
        z, d = P[:, 2], np.hypot(P[:, 0], P[:, 1])
        wide = np.interp(z, [0.30, 0.45, 0.60, 0.70, 0.76], [0.240, 0.214, 0.192, 0.178, 0.172])
        return smax(smax(d - wide, z - 0.762 + 0.030 * np.exp(-(d / 0.098) ** 4), 0.130), 0.36 - z, 0.05)

    def shape(P):
        x, y, z = P.T
        d = petal(np.abs(x), y, z)
        d = smin(d, petal(np.abs(y), x, z), 0.030)
        return smax(smin(d, neck(P), 0.070), -z, 0.015)          # flat where it rests on the floor

    peel_f = Field(shape, (-1.2, -1.2, -0.05), (1.2, 1.2, 0.85), sym=False)
    peel = skin_mesh(peel_f, top, under, half, sides)

    # ---------------------------------------------------------- the stem: a short bent bar, cut off straight
    way = Vector((math.cos(STEM_WAY), math.sin(STEM_WAY), 0))
    path = ds.spline([way * d + Vector((0, 0, z)) for (d, z), _ in STEM], 2)
    radii = np.interp(np.linspace(0, len(STEM) - 1, len(path)), range(len(STEM)), [s[1] for s in STEM])
    across, rows = way.cross(Vector((0, 0, 1))), []
    for i, (p, rad) in enumerate(zip(path, radii)):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        rows.append(ds.ellipse_ring(p, across, t.cross(across), rad, rad, 14))
    for out, k in ((0.018, 0.93), (0.027, 0.78)):
        rows.append(ds.ellipse_ring(path[-1] + t * out, across, t.cross(across), radii[-1] * k, radii[-1] * k, 14))
    stem = ds.loft("Stem", rows, [BROWN] * (len(rows) - 2) + [CUT], start=None, end=path[-1] + t * 0.030)

    parts = [peel, stem]
    for o in parts:
        print(f"[make] {o.name}: {ds.tris(o)} triangles")
    mats = materials(ds)
    for o in parts:
        ds.set_materials(o, mats)
    peel = ds.join(parts, "BananaPeel")
    ds.smooth(peel, 50)
    low = min(v.co.z for v in peel.data.vertices)
    for v in peel.data.vertices:
        v.co.z -= low                            # resting on the floor

    def detail(face):
        if face.material_index != PEEL:
            return 1.1
        return 0.35 if face.normal.z < -0.55 else 1.0       # nobody sees it from below

    ds.unwrap_weighted(peel, detail, size=TEX_SIZE)
    return peel


def edge_curve(n=30):
    """SKIN as a smooth curve of n points."""
    from human import pchip
    a, b = SKIN[0][0], SKIN[-1][0]
    f = pchip(*zip(*SKIN))
    return [(a + (b - a) * i / (n - 1), float(f(a + (b - a) * i / (n - 1)))) for i in range(n)]


def materials(ds):
    def shadow(g, color, dark, reach):
        ao = g.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 16
        ao.inputs["Distance"].default_value = reach
        return g.mix(color, g.ramp(ao.outputs["AO"], [(0.0, dark), (0.35, dark), (0.95, "#ffffff"), (1.0, "#ffffff")]), 1.0, "MULTIPLY")

    g = ds.Graph("Peel")
    ax, ay = g.math("ABSOLUTE", g.x), g.math("ABSOLUTE", g.y)
    r, v = g.math("MAXIMUM", ax, ay), g.math("MINIMUM", ax, ay)
    # deeper yellow low down, a lighter ridge on either side of each petal's middle line, a soft darker line between them
    yellow = g.mix("#f7bf00", "#fed508", g.maprange(g.z, 0.02, 0.22))
    far = g.math("MULTIPLY", g.maprange(r, 0.15, 0.24), g.maprange(r, 0.96, 0.60))
    ridge = g.math("MULTIPLY", g.maprange(g.math("ABSOLUTE", g.math("SUBTRACT", v, 0.095)), 0.070, 0.0), far)
    line = g.math("MULTIPLY", g.maprange(v, 0.050, 0.0), far)
    yellow = g.mix(yellow, "#ffe23c", g.math("MULTIPLY", ridge, 0.55))
    yellow = g.mix(yellow, "#f0b600", g.math("MULTIPLY", line, 0.45))
    part = g.math("MULTIPLY", g.maprange(g.math("SUBTRACT", r, v), 0.040, 0.0), g.maprange(g.z, 0.56, 0.34))       # where two petals meet
    yellow = g.mix(yellow, "#dc9c00", g.math("MULTIPLY", part, 0.70))
    yellow = shadow(g, yellow, "#e8ac26", 0.20)
    cream = shadow(g, g.mix("#e4c68c", "#f8e2b0", g.maprange(g.z, 0.0, 0.10)), "#a08460", 0.20)
    # how far a point lies below the skin's edge, in studs: by height on the petals, and round the side nearer the middle
    height = g.ramp(g.math("DIVIDE", r, 1.2), [(a / 1.2, (z / 0.4,) * 3 + (1.0,)) for a, z in edge_curve()])
    side = g.math("SUBTRACT", g.math("MULTIPLY", height, 0.4), g.z)
    at = g.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "below"
    beneath = g.math("MULTIPLY", g.math("SUBTRACT", at.outputs["Fac"], 0.55), 0.10)
    flesh = g.mixf(beneath, side, g.maprange(r, 0.46, 0.66))
    cream = g.mix("#d0a660", cream, g.maprange(flesh, 0.002, 0.018))               # the skin's shadow just under its edge
    g.finish(g.mix(yellow, cream, g.maprange(flesh, -0.003, 0.003)), 0.50,
             g.bump(g.maprange(flesh, 0.006, -0.006), 1.0, 0.010))

    b = ds.Graph("Stem")
    brown = b.mix("#64340a", "#8a5116", b.maprange(b.z, 0.72, 0.96))
    b.finish(shadow(b, brown, "#80603e", 0.07), 0.70)
    c = ds.Graph("Cut")
    c.finish("#a66b31", 0.70)
    return [g.mat, b.mat, c.mat]


def fill_empty_space():
    """The empty space of the baked maps is black, which darkens a small prop seen from far away. Every empty pixel gets
    the colour of the nearest painted one, in the PNG files and in the GLB. Painted pixels stay as they are."""
    import io
    import json
    import os
    import struct

    import numpy as np
    from PIL import Image

    folder = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out", "BananaPeel")

    # painted roughness is 0.50 or 0.70, so anything lower is empty or the darkened rim beside it, on every map
    empty = np.array(Image.open(os.path.join(folder, "BananaPeel_Rough.png")).convert("RGB"))[:, :, 1] < 120

    def fill(image):
        px = np.array(image.convert("RGB"))
        count, todo = int(empty.sum()), empty.copy()
        while todo.any() and not todo.all():
            for axis, step in ((0, 1), (0, -1), (1, 1), (1, -1)):
                near, free = np.roll(px, step, axis), np.roll(todo, step, axis)
                take = todo & ~free
                px[take], todo = near[take], todo & ~take
        return Image.fromarray(px).convert(image.mode), count

    for kind in ("Color", "Rough"):
        path = os.path.join(folder, f"BananaPeel_{kind}.png")
        image, count = fill(Image.open(path))
        image.save(path)
        print(f"{kind}: {count} empty pixels filled")
    path = os.path.join(folder, "BananaPeel.glb")
    data = open(path, "rb").read()
    size = struct.unpack_from("<I", data, 12)[0]
    doc, body = json.loads(data[20:20 + size]), data[20 + size + 8:]
    swap = {}
    for image in doc["images"]:
        view = doc["bufferViews"][image["bufferView"]]
        start = view.get("byteOffset", 0)
        if "Normal" in image.get("name", ""):    # its empty space is flat already
            continue
        picture, count = fill(Image.open(io.BytesIO(body[start:start + view["byteLength"]])))
        out = io.BytesIO()
        picture.save(out, "PNG")
        swap[image["bufferView"]] = out.getvalue()
        print(f"GLB {image.get('name')}: {count} empty pixels filled")
    packed = b""
    for i, view in enumerate(doc["bufferViews"]):
        start = view.get("byteOffset", 0)
        part = swap.get(i, body[start:start + view["byteLength"]])
        view["byteOffset"], view["byteLength"] = len(packed), len(part)
        packed += part + b"\0" * (-len(part) % 4)
    doc["buffers"][0]["byteLength"] = len(packed)
    head = json.dumps(doc, separators=(",", ":")).encode()
    head += b" " * (-len(head) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(head) + 8 + len(packed)))
        f.write(struct.pack("<I4s", len(head), b"JSON") + head + struct.pack("<I4s", len(packed), b"BIN\0") + packed)


if __name__ == "__main__":
    fill_empty_space()
