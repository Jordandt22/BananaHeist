"""The shop's gold chain: chunky interlocking oval links and a round medallion with a raised banana, reverse plain.

    py -3 Art/kit/make.py GoldChain [--bake]

Measured from Vault/Reference Images/gear/chain.png, sized and placed as in chain_preview.png on the finished monkey
(out/Monkey/Monkey.glb, 4 studs tall), so it scales with the monkey. The front is -y; the viewer's right is +x.
The chain lies on the shoulders under the head, over the bag's strap in front and under it behind, where the strap leaves
the shoulder for the bag. The medallion hangs just in front of the strap.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

TEX_SIZE = 512
PREVIEW_RES = (900, 900)
VIEWS = {"front": (0, -1, 0.02), "side": (1, 0, 0.02), "back": (0, 1, 0.02), "threequarter": (0.62, -1, 0.16)}

GOLD, AMBER, BANANA = "#ffc000", "#ec9a00", "#ffdf00"

LINKS = 26                                       # even: one link in the middle of the front, inside the bail, and one behind the neck
LONG, WIDE, WIRE = 0.238, 0.165, 0.063           # a link outside, and its wire
BEND, SIDES = 6, 7                               # segments round each end of a link; sides of the wire
# half of the chain's middle line on the monkey, from the middle of the front over its left shoulder to the back of the neck:
# the place, and which way is away from the body there
PATH = [((0.0, -0.595, 1.945), (0, -1, 0)), ((0.135, -0.562, 1.978), (0.1, -1, 0.1)), ((0.275, -0.468, 2.052), (0.3, -1, 0.3)),
        ((0.405, -0.315, 2.150), (0.4, -0.7, 0.7)), ((0.500, -0.130, 2.226), (0.3, -0.2, 1)), ((0.530, 0.030, 2.230), (0.3, 0, 1)),
        ((0.532, 0.165, 2.142), (0.5, 0.3, 0.8)), ((0.410, 0.292, 2.108), (0.5, 0.7, 0.3)), ((0.210, 0.362, 2.122), (0.3, 1, 0)),
        ((0.0, 0.385, 2.130), (0, 1, 0))]

PX = 0.535 / 275                                 # studs per pixel of the sheet, for the medallion
DISC, DISC_AT, LEAN = 0.2675, -0.388, 3          # its radius, its middle below the front link, and degrees that its foot stands forward
FIELD = 0.034                                    # the recessed field, from the disc's middle
RIM = [(0.222, FIELD), (0.230, 0.055), (0.246, 0.062), (0.261, 0.053), (DISC, 0.031)]
ROUND = 44
# the banana's middle line on the front view, from its tip to the end of the stem: pixels, and half its width there
FRUIT = [(180, 560, 8), (184, 564, 13), (192, 571, 18), (210, 585, 27), (236, 597, 36), (265, 600, 41), (295, 591, 44), (320, 569, 42),
         (335, 545, 32), (339, 528, 20), (339, 517, 13.5), (338, 505, 11), (338, 494, 14), (338, 487, 16.5), (338, 482, 14)]
FRUIT_MIDDLE, FRUIT_HIGH = (274, 563), 0.103     # the disc's middle there; how far the fruit stands out of the field


def monkey(ds):
    from Fedora import monkey as wearer
    return wearer(ds)


def metal(ds, name, color, light, deep, dark, reach, rough):
    """Warm gold: lighter where it faces up, deeper where it faces down and in its hollows. Faces with no light at all are
    buried and stay bright, or they bleed out."""
    g = ds.Graph(name)
    ao = g.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 32
    ao.inputs["Distance"].default_value = reach
    shade = g.ramp(ao.outputs["AO"], [(0.0, "#ffffff"), (0.04, "#ffffff"), (0.22, dark), (0.85, "#ffffff"), (1.0, "#ffffff")])
    lit = g.mix(color, light, g.maprange(g.nz, 0.1, 1.0))
    lit = g.mix(lit, deep, g.maprange(g.nz, 0.0, -1.0))
    return g.finish(g.mix(lit, shade, 1.0, "MULTIPLY"), rough)


def curve(rows, steps=24):
    """A smooth line through the rows, finely stepped. Mirrored at both ends, so that it crosses the middle square."""
    flip = lambda r: (-r[0],) + tuple(r[1:3]) + (-r[3],) + tuple(r[4:])
    rows = [flip(rows[1])] + rows + [flip(rows[-2])]
    out = []
    for i in range(1, len(rows) - 2):
        p0, p1, p2, p3 = rows[i - 1:i + 3]
        for k in range(steps):
            t = k / steps
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
                             for a, b, c, d in zip(p0, p1, p2, p3)))
    return out + [rows[-2]]


def places():
    """Where the links sit on the left half, front to back: middle, along, and the way its flat side is wide."""
    from mathutils import Vector

    fine = curve([a + tuple(b) for a, b in PATH])
    run = [0.0]
    for a, b in zip(fine, fine[1:]):
        run.append(run[-1] + math.dist(a[:3], b[:3]))
    half, out = LINKS // 2, []
    for k in range(half + 1):
        goal = run[-1] * k / half
        i = min(max(j for j, r in enumerate(run) if r <= goal + 1e-9), len(fine) - 2)
        t = (goal - run[i]) / (run[i + 1] - run[i])
        at = Vector([a + (b - a) * t for a, b in zip(fine[i][:3], fine[i + 1][:3])])
        along = Vector((1, 0, 0)) if k in (0, half) else (Vector(fine[min(i + 4, len(fine) - 1)][:3]) - Vector(fine[max(i - 3, 0)][:3])).normalized()
        away = Vector([a + (b - a) * t for a, b in zip(fine[i][3:], fine[i + 1][3:])])
        away = (away - along * away.dot(along)).normalized()
        # the front link lies flat, inside the bail, and the back one stands; on the shoulders both kinds lean, and lie closer
        turn = math.radians(90 * (k % 2) + 45 * min(1.0, k / 3, (half - k) / 3))
        out.append((at, along, away * math.cos(turn) + along.cross(away) * math.sin(turn)))
    print(f"[make] {LINKS} links, {run[-1] / half:.4f} studs apart; ends overlap by {LONG - 2 * WIRE - run[-1] / half:+.4f}")
    return out


def build(out_dir):
    import bmesh
    import bpy
    from mathutils import Vector

    import dsart as ds

    CHAIN, CHARM, AMBERS, FRUITS = range(4)
    bm = bmesh.new()

    def skin(rings, mat, around=True, along=False):
        """Quads between the rings; closed round each ring, and from the last ring to the first."""
        n = len(rings[0])
        for i in range(len(rings) if along else len(rings) - 1):
            a, b = rings[i], rings[(i + 1) % len(rings)]
            for k in range(n if around else n - 1):
                bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k])).material_index = mat

    def cap(ring, at, mat):
        middle = bm.verts.new(at)
        for k in range(len(ring)):
            bm.faces.new((ring[k], ring[(k + 1) % len(ring)], middle)).material_index = mat

    # ---- links
    r = WIRE / 2 * 1.04                                     # flat sides look thinner than a round wire
    long, wide = LONG / 2 - WIRE / 2, WIDE / 2 - WIRE / 2   # to the middle of the wire

    def link(at, along, flat):
        up, rings = along.cross(flat), []
        for end in (1, -1):
            for k in range(BEND + 1):
                w = math.pi * (k / BEND - 0.5)
                out = (along * math.cos(w) + flat * math.sin(w)) * end
                spot = at + along * end * (long - wide) + out * wide
                rings.append([bm.verts.new(spot + out * math.cos(a) * r + up * math.sin(a) * r)
                              for a in (2 * math.pi * (j + 0.5) / SIDES for j in range(SIDES))])
        skin(rings, CHAIN, along=True)

    spots = places()
    mirror = lambda v: Vector((-v.x, v.y, v.z))
    for k, (at, along, flat) in enumerate(spots):
        link(at, along, flat)
        if 0 < k < len(spots) - 1:
            link(mirror(at), mirror(along), mirror(flat))

    # ---- bail and medallion, hung on the front link and leaning a little
    hook, c, s = spots[0][0], math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN))

    def hang(x, y, z):
        return bm.verts.new(hook + Vector((x, y * c + z * s, z * c - y * s)))

    rings = []
    for k in range(16):
        w = 2 * math.pi * k / 16
        low = math.cos(w) < 0
        y, z = 0.095 * math.copysign(abs(math.sin(w)) ** (1.25 if low else 0.85), math.sin(w)), math.cos(w) * (0.134 if low else 0.084)
        ny, nz = math.sin(w), math.cos(w)
        h, t = 0.042 - 0.005 * max(0.0, -math.cos(w)), 0.011
        rings.append([hang(x, y + ny * d, z + nz * d) for x, d in
                      ((-h, 0), (-0.72 * h, t), (0.72 * h, t), (h, 0), (0.72 * h, -t), (-0.72 * h, -t))])
    skin(rings, CHARM, along=True)

    def ring(radius, y):
        return [hang(radius * math.sin(a), y, DISC_AT + radius * math.cos(a)) for a in (2 * math.pi * k / ROUND for k in range(ROUND))]

    rows = [ring(radius, -y) for radius, y in RIM] + [ring(radius, y) for radius, y in reversed(RIM)]
    skin(rows, CHARM)
    for row, side in ((rows[0], -1), (rows[-1], 1)):
        cap(row, hang(0, side * FIELD, DISC_AT).co, AMBERS)

    # ---- the banana, standing out of the field, with one line along it
    wide_most = max(f[2] for f in FRUIT)
    rings = []
    fruit = []
    for i in range(len(FRUIT) - 1):                         # a smooth outline: one more slice between the big ones
        p0, p1, p2, p3 = FRUIT[max(i - 1, 0)], FRUIT[i], FRUIT[i + 1], FRUIT[min(i + 2, len(FRUIT) - 1)]
        fruit.append(p1)
        if 2 <= i <= 8:
            fruit.append(tuple((9 * (b + c) - a - d) / 16 for a, b, c, d in zip(p0, p1, p2, p3)))
    fruit.append(FRUIT[-1])
    for i, (px, py, half) in enumerate(fruit):
        a, b = fruit[max(i - 1, 0)], fruit[min(i + 1, len(fruit) - 1)]
        dx, dz = b[0] - a[0], a[1] - b[1]
        far = math.hypot(dx, dz)
        qx, qz = -dz / far, dx / far                        # across it, towards its inside
        x, z, high = (px - FRUIT_MIDDLE[0]) * PX, (FRUIT_MIDDLE[1] - py) * PX, FRUIT_HIGH * (half / wide_most) ** 0.72
        line = 0.12 if 3 <= i <= 15 else 0.0                 # the line runs over the fruit, not over its tip and stem
        row = []
        for deg in (0, 32, 62, 84, 94, 104, 128, 152, 180):
            w = math.radians(deg)
            dip = 1 - (line if deg == 94 else 0)
            row.append(hang(x + qx * half * PX * math.cos(w), -FIELD + 0.006 - (high + 0.006) * math.sin(w) * dip, DISC_AT + z + qz * half * PX * math.cos(w)))
        rings.append(row)
    skin(rings, FRUITS)
    for row in (rings[0], rings[-1]):
        cap(row, sum((v.co for v in row), Vector()) / len(row), FRUITS)

    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    open_edges = sum(1 for e in bm.edges if len(e.link_faces) != 2)
    print(f"[make] {open_edges} edges that are not between two faces")
    me = bpy.data.meshes.new("GoldChain")
    bm.to_mesh(me)
    bm.free()
    chain = bpy.data.objects.new("GoldChain", me)
    bpy.context.scene.collection.objects.link(chain)
    gold = lambda name, reach: metal(ds, name, GOLD, "#ffe038", "#f79a00", "#e8a63e", reach, 0.30)
    ds.set_materials(chain, [gold("Links", 0.07), gold("Medallion", 0.06), metal(ds, "Field", AMBER, AMBER, AMBER, "#dc9c34", 0.10, 0.55),
                             metal(ds, "Banana", BANANA, "#fff452", "#f7b200", "#eaa830", 0.05, 0.32)])
    ds.smooth(chain, 66)
    names = [m.name for m in chain.data.materials]
    detail = {"Links": 0.8, "Medallion": 1.0, "Field": 0.7, "Banana": 1.5}
    ds.unwrap_weighted(chain, lambda face: detail[names[face.material_index]], size=TEX_SIZE)
    return chain
