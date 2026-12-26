"""The bandana that tells players apart: a headband with a knot and two loose ends at the back of the monkey's head.

    py -3 Art/kit/make.py Bandana [--bake]
    py -3 Art/build/Bandana.py                  after every bake: fills the unused texture space with cloth

It is shaped on the finished head (out/Monkey/Monkey.glb), so rebuild it if the head changes. The cloth is painted
near white and the game tints it, so one mesh and one set of maps serve every colour.
"""
import math
import os

TEX_SIZE = 512
# the preview colours; Roblox's bluish light needs other tints for yellow and pink, see Art/assets.json
# picked so that colour-blind players can tell them apart too, from each other and from the fur
COLORS = {"Blue": "#1f66f0", "Yellow": "#ffe03a", "Green": "#1fb86a", "Pink": "#ff8fc8"}
CLOTH = "#f4f4f4"

MID_Y = 0.156                               # the middle of the skull, front to back
COLUMNS = 72
# how high the middle of the band runs, by degrees from the front: over the brows, over the ears, down to the knot
HEIGHTS = [(0, 3.565), (45, 3.55), (80, 3.515), (100, 3.49), (122, 3.37), (150, 3.23), (180, 3.17)]
WIDTHS = [(0, 0.25), (100, 0.25), (140, 0.23), (165, 0.17), (180, 0.13)]


def smooth_step(points, at):
    """Reads a table of (place, value), easing between the entries."""
    for (a, va), (b, vb) in zip(points, points[1:]):
        if at <= b:
            t = (at - a) / (b - a)
            return va + (vb - va) * t
    return points[-1][1]


def table(points, degrees):
    """The table's value at an angle, averaged over 20 degrees so the band has no corners."""
    turns = [abs((degrees + d + 180) % 360 - 180) for d in range(-10, 11, 2)]
    return sum(smooth_step(points, t) for t in turns) / len(turns)


def monkey(ds):
    import bpy
    before = set(bpy.data.objects)
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    bpy.ops.import_scene.gltf(filepath=os.path.join(here, "out", "Monkey", "Monkey.glb"))
    return [o for o in bpy.data.objects if o not in before and o.type == "MESH"]


def fit(ds):
    return monkey(ds)


def cloth(ds, name="Cloth", tint=CLOTH):
    """Cloth with soft shade in the creases. Where there is no light at all (cloth buried in the knot) it stays
    bright, or the dark would bleed out along the joins."""
    g = ds.Graph(name)
    ao = g.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 32
    ao.inputs["Distance"].default_value = 0.10
    shade = g.ramp(ao.outputs["AO"], [(0.0, "#ffffff"), (0.05, "#ffffff"), (0.16, "#9c9c9c"), (1.0, "#ffffff")])
    g.finish(g.mix(tint, shade, 1.0, "MULTIPLY"), 0.85)
    return g.mat


def build(out_dir):
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree

    import dsart as ds  # inside build(): make.py loads this file outside Blender first

    head = monkey(ds)
    m, me = head[0].matrix_world, head[0].data
    tree = BVHTree.FromPolygons([m @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons])
    for o in head:
        bpy.data.objects.remove(o, do_unlink=True)

    def out(degrees):
        a = math.radians(degrees)
        return Vector((math.sin(a), -math.cos(a), 0))      # 0 is the front, 90 the monkey's left

    def radius(degrees, z):
        hit = tree.ray_cast(Vector((0, MID_Y, z)) + out(degrees) * 0.85, -out(degrees))
        return 0.85 - hit[3]

    # ---- band: rows across the cloth: (place from the lower edge -1 to the upper edge 1, height off the head)
    rows = [(-1.0, -0.03), (-1.0, 0.030), (-0.86, 0.044), (-0.55, 0.052), (-0.2, 0.054), (0.2, 0.054), (0.55, 0.052),
            (0.86, 0.044), (1.0, 0.030), (1.0, -0.03)]
    grid = []
    for across, lift in rows:
        spots = []
        for i in range(COLUMNS):
            deg = 360 * i / COLUMNS
            z = table(HEIGHTS, deg) + across * table(WIDTHS, deg) / 2
            spots.append((deg, z, radius(deg, z)))
        ring = []
        for i, (deg, z, r) in enumerate(spots):
            # cloth stretches over small dips instead of following them
            near = [spots[(i + k) % COLUMNS][2] for k in range(-2, 3)]
            r = max(r, sum(near) / 5)
            back = 1 - min(1, abs(180 - deg) / 75)          # folds gather towards the knot
            fold = math.sin(across * 5.2 + deg * 0.035) * 0.013 * back * (abs(across) < 0.9)
            ring.append(Vector((0, MID_Y, z)) + out(deg) * (r + lift + fold))
        grid.append(ring)
    band = ds.loft("Band", grid, start=None, end=None)

    # ---- knot: a squashed ball, pinched where the ends come out
    at = Vector((0, MID_Y + radius(180, 3.17) + 0.075, 3.17))
    rings = []
    for i in range(1, 10):
        t = math.pi * i / 10
        ring = []
        for j in range(20):
            a = 2 * math.pi * j / 20
            wide = math.sin(t) ** 0.55                      # a roll of cloth, not a ball
            r = 1 + 0.13 * math.cos(4 * a + 0.8 + 1.1 * math.cos(t))        # soft folds that twist along it
            ring.append(at + Vector((-math.cos(t) * 0.118, wide * math.cos(a) * 0.082 * r,
                                     wide * math.sin(a) * 0.108 * r)))
        rings.append(ring)
    knot = ds.loft("Knot", rings, start=at + Vector((-0.132, 0, 0)), end=at + Vector((0.132, 0, 0)))

    # ---- the two loose ends: (sideways, behind the knot, height, half width)
    ends = []
    for name, side, spots in (
            ("LongEnd", 1, [(0.02, 0.00, 0.00, 0.035), (0.09, 0.055, -0.07, 0.060), (0.15, 0.075, -0.20, 0.088),
                            (0.20, 0.070, -0.36, 0.110), (0.27, 0.105, -0.53, 0.125)]),
            ("ShortEnd", -1, [(0.02, 0.00, 0.00, 0.035), (0.11, 0.055, -0.05, 0.060), (0.20, 0.080, -0.14, 0.085),
                              (0.27, 0.080, -0.27, 0.105), (0.36, 0.115, -0.39, 0.115)])):
        path = ds.spline([at + Vector((side * x, y, z)) for x, y, z, _ in spots], 4)
        half = [v.x for v in ds.spline([(w, 0, 0) for *_, w in spots], 4)]
        rings = []
        for i, p in enumerate(path):
            along = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            across = along.cross(Vector((0, 1, 0))).normalized()
            up = across.cross(along).normalized()
            up = up if up.y > 0 else -up
            across = across if across.x > 0 else -across
            t = i / (len(path) - 1)
            ring = []
            for a, b in ((-1, 0), (-0.8, 0.8), (-0.35, 1), (0.35, 1), (0.8, 0.8), (1, 0), (0.8, -0.8), (0.35, -1),
                         (-0.35, -1), (-0.8, -0.8)):
                wave = 0.034 * math.cos(a * 2.6 + 0.5) * min(1, t * 1.6)      # one soft fold down its length
                cut = along * (0.055 * a * side * max(0, t - 0.75) / 0.25)      # the end is cut at an angle
                ring.append(p + across * a * half[i] + up * (b * 0.018 + wave) + cut)
            rings.append(ring)
        ends.append(ds.loft(name, rings))

    bandana = ds.join([band, knot] + ends, "Bandana")
    ds.set_materials(bandana, [cloth(ds)])
    ds.smooth(bandana, 50)
    return bandana


def fill_empty_space():
    """The bake leaves unused texture space black, and far away it blends into the cloth and darkens the colour.
    Paints it like the cloth, in the PNG files and inside the GLB."""
    import io
    import json
    import struct

    import numpy as np
    from PIL import Image

    folder = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out", "Bandana")

    def fill(image):
        """Empty space gets the map's usual value. No real cloth is darker than 100 in green, on any of the maps
        (in the GLB, green is the roughness), so anything below that is empty or the blurred rim next to it."""
        mode, px = image.mode, np.array(image.convert("RGB"))
        empty = px[:, :, 1] < 100
        px[empty] = np.median(px[~empty], axis=0)
        return Image.fromarray(px).convert(mode), int(empty.sum())

    for kind in ("Color", "Rough"):
        path = os.path.join(folder, f"Bandana_{kind}.png")
        image, count = fill(Image.open(path))
        image.save(path)
        print(f"{kind}: {count} empty pixels filled")

    path = os.path.join(folder, "Bandana.glb")
    data = open(path, "rb").read()
    size = struct.unpack_from("<I", data, 12)[0]
    doc, body = json.loads(data[20:20 + size]), data[20 + size + 8:]
    swap = {}
    for image in doc["images"]:
        view = doc["bufferViews"][image["bufferView"]]
        start = view.get("byteOffset", 0)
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
