"""The shop's purple bow tie: two puffed wings with a soft crease, a dark round knot, and a thick dark band round the neck.

    py -3 Art/kit/make.py BowTie [--bake]
    blender -b --factory-startup -P Art/kit/neck_fit.py -- BowTie       on the monkey, standing, walking, running, crouching

The bow is measured from Vault/Reference Images/gear/bowtie.png and sized as in bowtie_preview.png on the finished monkey
(out/Monkey/Monkey.glb, 4 studs tall), so it scales with the monkey. The band lies tight round that monkey's neck (creator,
2026-12-27). The bag's strap runs under it in front and leaves over its top edge behind the left shoulder, so the band is low
there. The front is -y; the bow is the same on both sides of x = 0.
"""
import math

TEX_SIZE = 512
PREVIEW_RES = (900, 620)
VIEWS = {"front": (0, -1, 0.10), "side": (-1, 0, 0.05), "back": (0, 1, 0.05), "threequarter": (0.45, -1, 0.30)}

WING, WING_LIGHT, WING_DEEP, WING_FOLD = "#a81ccf", "#cb36f2", "#7a0e98", "#8a2aa8"
DARK, DARK_LIGHT, DARK_DEEP, DARK_FOLD = "#530a70", "#6d1a8c", "#3f0554", "#8f7a9c"

PX = 0.438 / 196                                 # studs per pixel of the sheet
MIDDLE = (-0.472, 1.990)                         # the bow's middle: y, z
# a wing, from inside the knot outward: distance from the middle, half height, half thickness, depth of the crease; pixels
WINGS = [(14, 36, 26, 14), (36, 45, 31, 19), (56, 60, 38, 23), (78, 77.5, 46, 21), (100, 89.5, 52, 14), (120, 96.5, 55, 6), (140, 99, 55, 0)]
TIP, BLUNT = 196, 2.25                           # where the wing ends, and how square that end is
BACK = 14                                        # pixels that the wing's end stands further back
KNOT = (43, 58, 44, -22)                         # half width, half height, half depth, and its middle before the wings'
# the band, from the front round to the back: degrees, its outside's distance from the middle, height of its middle, lean inward
BAND = [(0, 0.428, 2.056, 10), (25, 0.428, 2.066, 10), (45, 0.438, 2.100, 8), (62, 0.466, 2.142, 5), (77, 0.494, 2.168, 3), (92, 0.505, 2.176, 3),
        (107, 0.490, 2.170, 3), (125, 0.442, 2.154, 5), (145, 0.392, 2.144, 8), (165, 0.358, 2.138, 9), (180, 0.348, 2.137, 9)]
BAND_HIGH, BAND_THICK, BAND_ROUND = 0.190, 0.070, 0.032


def cloth(ds, name, color, light, deep, fold, reach, rough):
    """A plain colour, lighter where it faces up, deeper where it faces down and in its folds."""
    g = ds.Graph(name)
    lit = g.mix(color, light, g.maprange(g.nz, 0.15, 1.0))
    lit = g.mix(lit, deep, g.maprange(g.nz, -0.10, -1.0))
    ao = g.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 32
    ao.inputs["Distance"].default_value = reach
    shade = g.ramp(ao.outputs["AO"], [(0.0, "#ffffff"), (0.03, "#ffffff"), (0.25, fold), (0.85, "#ffffff"), (1.0, "#ffffff")])
    g.bsdf.inputs["Specular IOR Level"].default_value = 0.35
    return g.finish(g.mix(lit, shade, 1.0, "MULTIPLY"), rough)


def power(c, p):
    return math.copysign(abs(c) ** (2 / p), c)


def wing(ds, side):
    """Upright rings from the knot to the wing's end; the crease is pressed into the front, less into the back."""
    from human import pchip
    from mathutils import Vector

    high, thick, crease = (pchip([r[0] for r in WINGS], [r[k] for r in WINGS]) for k in (1, 2, 3))
    last = WINGS[-1][0]
    at = [14, 31, 47, 63, 79, 95, 110, 124, 135] + [last + (TIP - last) * math.sin(math.radians(a)) for a in (11, 24, 37, 49, 60, 70, 79, 85.5)]
    turns = [0, 5, 11, 19, 30, 45, 60, 74, 87, 100, 115, 134, 156]
    turns = turns + [180] + [360 - a for a in reversed(turns[1:])]                       # 0 is the front
    rings = []
    for x in at:
        if x <= last:
            h, t, c = (float(f(x)) for f in (high, thick, crease))
        else:                                                                            # a blunt round end
            k = (1 - ((x - last) / (TIP - last)) ** BLUNT) ** (1 / BLUNT)
            h, t, c = WINGS[-1][1] * k, WINGS[-1][2] * (1 - ((x - last) / (TIP - last)) ** 2) ** 0.5, 0.0
        ring = []
        for a in turns:
            y, z = -t * power(math.cos(math.radians(a)), 2.2), h * power(math.sin(math.radians(a)), 2.2)
            press = c * math.exp(-(z / (0.24 * h)) ** 2)
            y += press if y < 0 else -0.5 * press
            ring.append(Vector((side * x * PX, MIDDLE[0] + (y + BACK * (x / TIP) ** 2) * PX, MIDDLE[1] + z * PX)))
        rings.append(ring)
    end = (side * TIP * PX, MIDDLE[0] + BACK * PX, MIDDLE[1])
    return ds.loft("Wing", rings, start="flat", end=end)


def knot(ds):
    """A barrel with rounded edges, standing upright."""
    from mathutils import Vector

    w, h, d, out = (v * PX for v in KNOT)
    rings, n = [], 28
    for a in (-78, -62, -45, -27, -9, 9, 27, 45, 62, 78):
        z, k = h * power(math.sin(math.radians(a)), 2.8), math.cos(math.radians(a)) ** (2 / 3.0)
        rings.append([Vector((w * k * power(math.sin(2 * math.pi * i / n), 2.7), MIDDLE[0] + out - d * k * power(math.cos(2 * math.pi * i / n), 2.6),
                              MIDDLE[1] + z)) for i in range(n)])
    y = MIDDLE[0] + out
    return ds.loft("Knot", rings, start=(0, y, MIDDLE[1] - h), end=(0, y, MIDDLE[1] + h))


def band(ds):
    """The band: a tall rounded section swept round the neck."""
    import bmesh
    import bpy
    from human import pchip
    from mathutils import Vector

    whole = [(-r[0],) + r[1:] for r in reversed(BAND[1:3])] + BAND + [(360 - r[0],) + r[1:] for r in reversed(BAND[-3:-1])]
    far, up, lean = (pchip([r[0] for r in whole], [r[k] for r in whole]) for k in (1, 2, 3))
    line = lambda a: (lambda b: Vector((math.sin(math.radians(a)) * far(b), -math.cos(math.radians(a)) * far(b), up(b))))(abs((a + 180) % 360 - 180))
    # evenly spaced along the line, closer where it bends
    fine = [line(a / 4) for a in range(1442)]
    run = [0.0]
    for p, q, o in zip(fine, fine[1:], fine[2:]):
        run.append(run[-1] + (q - p).length + 0.5 * (q - p).angle(o - q))
    n, places, i = 58, [], 0
    for k in range(n):
        while run[i + 1] < run[-1] * k / n:
            i += 1
        places.append((i + (run[-1] * k / n - run[i]) / (run[i + 1] - run[i])) / 4)
    h, t, r = BAND_HIGH / 2, BAND_THICK, BAND_ROUND
    s = r * (1 - math.sqrt(0.5))
    section = [(-r, h), (-s, h - s), (0.0, h - r), (0.004, 0.0), (0.0, -h + r), (-s, -h + s), (-r, -h), (-t + r, -h), (-t, -h + r), (-t, h - r), (-t + r, h)]
    bm = bmesh.new()
    rows = []
    for a in places:
        p, along = line(a), line(a + 0.5) - line(a - 0.5)
        out = Vector((along.y, -along.x, 0)).normalized()
        if out.dot(Vector((p.x, p.y, 0))) < 0:
            out = -out
        k = math.radians(lean(abs((a + 180) % 360 - 180)))
        top = Vector((0, 0, math.cos(k))) - out * math.sin(k)
        side = out * math.cos(k) + Vector((0, 0, math.sin(k)))
        rows.append([bm.verts.new(p + side * u + top * v) for u, v in section])
    for i, a in enumerate(rows):
        b = rows[(i + 1) % n]
        for j in range(len(section)):
            q = (j + 1) % len(section)
            bm.faces.new((a[j], b[j], b[q], a[q]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("Band")
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new("Band", me)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def build(out_dir):
    import dsart as ds
    from mathutils import Vector

    bright = cloth(ds, "Purple", WING, WING_LIGHT, WING_DEEP, WING_FOLD, 0.10, 0.60)
    dark = cloth(ds, "Dark", DARK, DARK_LIGHT, DARK_DEEP, DARK_FOLD, 0.08, 0.65)
    parts = [wing(ds, 1), wing(ds, -1), knot(ds), band(ds)]
    for p, m in zip(parts, (bright, bright, dark, dark)):
        ds.set_materials(p, [m])
    bow = ds.join(parts, "BowTie")
    ds.smooth(bow, 110)                                      # the crease stays soft
    names = [m.name for m in bow.data.materials]

    def detail(face):
        c = face.center
        if names[face.material_index].startswith("Dark") and face.normal.dot(Vector((c.x, c.y, 0))) < -0.2 * math.hypot(c.x, c.y) and math.hypot(c.x, c.y) < 0.54:
            return 0.5                                       # the band's inside, on the neck
        return 1.0
    ds.unwrap_weighted(bow, detail, size=TEX_SIZE)
    return bow
