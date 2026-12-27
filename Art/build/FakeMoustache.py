"""The shop's fake moustache: two fat black curls with rounded tips that meet in a notch under the nose.

    py -3 Art/kit/make.py FakeMoustache [--bake]
    py -3 Art/kit/hat_fit.py FakeMoustache         on the monkey with its bandana, close up

The curl measured from Vault/Reference Images/gear/moustache.png, in pixels; placed as in moustache_preview.png on the
finished monkey (out/Monkey/Monkey.glb, 4 studs tall), so it scales with the monkey. The front is -y. The body sits a
little inside the muzzle; the curls stand far enough forward to pass in front of the sunglasses (build/Sunglasses.py).
One half is built and the other mirrored, as one closed shell.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

TEX_SIZE = 256
PREVIEW_RES = (900, 700)
VIEWS = {"front": (0, -1, 0.03), "side": (1, 0, 0.03), "back": (0, 1, 0.03), "threequarter": (0.62, -1, 0.30)}

BLACK = "#121111"
SX, SZ = 0.00178, 0.00150                        # studs per pixel, across and up: a little flatter than the sheet, like the preview, for the grin
NOTCH, NOTCH_Z = 355, 2.722                      # the notch's height on the sheet, and on the monkey: just above the foot of the nose
HOLE = (200, 333)                                # the middle of the open space inside the curl
SIDES, STEP = 16, 0.042                          # points round a slice; studs between slices, closer where it bends

# the middle of the curl from the notch to its tip: pixels from the middle, pixels down the sheet, half its height there in
# pixels, y in studs, half its depth in studs, degrees that its top leans back, behind the nose. The body is a tenth slimmer
# than on the sheet, taken off its foot, for the grin.
CURL = [(0, 398, 43, -0.786, 0.050, 38), (8, 398, 50, -0.791, 0.066, 38), (19, 396.5, 57, -0.797, 0.079, 37), (39, 395.5, 65.5, -0.806, 0.091, 32),
        (59, 397, 70.5, -0.815, 0.098, 24), (79, 401, 72, -0.822, 0.101, 15), (99, 407, 71, -0.825, 0.102, 7), (119, 414.5, 68.5, -0.824, 0.102, 2),
        (139, 421.5, 65.5, -0.817, 0.101, 0), (159, 427, 64, -0.807, 0.100, 0), (179, 431, 63.5, -0.797, 0.098, 0), (200, 433, 64, -0.785, 0.096, 0),
        (240, 428.5, 63.5, -0.757, 0.092, 0), (271.5, 404.5, 59, -0.737, 0.085, 0), (288, 369.5, 54, -0.733, 0.079, 0), (290, 333, 48, -0.742, 0.073, 0),
        (278.5, 300.5, 43, -0.747, 0.067, 0), (253.7, 278.8, 38.5, -0.760, 0.063, 0), (215, 265, 36.5, -0.784, 0.061, 0), (173, 277.5, 36, -0.807, 0.060, 0)]


def monkey(ds):
    from Fedora import monkey as wearer
    return wearer(ds)


def rubber(ds, name, color, dark, reach, rough):
    """Plain black, darker in the crease. Faces with no light at all are buried and stay bright, or they bleed out."""
    g = ds.Graph(name)
    ao = g.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 32
    ao.inputs["Distance"].default_value = reach
    shade = g.ramp(ao.outputs["AO"], [(0.0, "#ffffff"), (0.05, "#ffffff"), (0.30, dark), (0.84, "#ffffff"), (1.0, "#ffffff")])
    return g.finish(g.mix(color, shade, 1.0, "MULTIPLY"), rough)


def smooth(x, a, b):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def slices():
    """The curl's slices, evenly along it and closer together in the bends: the row of CURL there, and which way is towards
    the inside of the curl, across and down the sheet."""
    fine = []
    for i in range(len(CURL) - 1):
        p0, p1, p2, p3 = CURL[max(i - 1, 0)], CURL[i], CURL[i + 1], CURL[min(i + 2, len(CURL) - 1)]
        for k in range(16):
            t = k / 16
            fine.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
                              for a, b, c, d in zip(p0, p1, p2, p3)))
    fine.append(CURL[-1])
    way = [math.atan2(b[1] - a[1], b[0] - a[0]) for a, b in zip(fine, fine[1:])]
    cost = [0.0]
    for i, (a, b) in enumerate(zip(fine, fine[1:])):
        turn = 0.0 if i == 0 else abs((way[i] - way[i - 1] + math.pi) % (2 * math.pi) - math.pi)
        cost.append(cost[-1] + math.dist(a[:2], b[:2]) * SX + 0.16 * turn + 0.9 * SX * abs(b[2] - a[2]))
    n = round(cost[-1] / STEP)
    out, i, curled = [], 0, False
    for k in range(n + 1):
        goal = cost[-1] * k / n
        while i < len(cost) - 2 and cost[i + 1] < goal:
            i += 1
        t = (goal - cost[i]) / max(1e-9, cost[i + 1] - cost[i])
        spot = tuple(a + (b - a) * t for a, b in zip(fine[i], fine[i + 1]))
        back, on = fine[max(i - 4, 0)], fine[min(i + 5, len(fine) - 1)]
        curled = curled or spot[0] > HOLE[0]
        # square to the body; in the curl towards the middle of its hole, so that the hole comes out round
        f = 1.0 if curled else smooth(spot[0], 140, HOLE[0])
        far, gap = math.hypot(on[0] - back[0], on[1] - back[1]), math.hypot(HOLE[0] - spot[0], HOLE[1] - spot[1])
        square, middle = ((on[1] - back[1]) / far, (back[0] - on[0]) / far), ((HOLE[0] - spot[0]) / gap, (HOLE[1] - spot[1]) / gap)
        inward = tuple(a + (b - a) * f for a, b in zip(square, middle))
        f = smooth(spot[0], 30, 110)                      # and upright beside the notch
        inward = (inward[0] * f, inward[1] * f + f - 1)
        size = math.hypot(*inward)
        out.append((spot, (inward[0] / size, inward[1] / size)))
    return out


def build(out_dir):
    import bmesh
    import bpy
    from mathutils import Vector

    import dsart as ds

    bm = bmesh.new()
    rings = []

    def studs(u, v, y):
        return Vector((u * SX, y, NOTCH_Z - (v - NOTCH) * SZ))

    def ring(u, v, half, y, deep, lean, inward):
        high = Vector((inward[0] * SX, 0, -inward[1] * SZ)) * half
        fore, lean = Vector((0, -1, 0)), math.radians(lean)
        up = high.normalized()
        tilted, front = up * math.cos(lean) - fore * math.sin(lean), fore * math.cos(lean) + up * math.sin(lean)
        rings.append([bm.verts.new(studs(u, v, y) + front * math.cos(w) * deep + tilted * math.sin(w) * high.length)
                      for w in (2 * math.pi * k / SIDES for k in range(SIDES))])

    cut = slices()
    for spot, inward in cut:
        ring(*spot, inward)
    for v in rings[0]:
        v.co.x = 0.0
    (u, v, half, y, deep, lean), inward = cut[-1]           # the rounded tip, on along the curl
    on = (-inward[1], inward[0])
    for w in (24, 47, 69):
        a = math.radians(w)
        ring(u + on[0] * half * math.sin(a), v + on[1] * half * math.sin(a), half * math.cos(a), y, deep * math.cos(a), lean, inward)
    tip = bm.verts.new(studs(u + on[0] * half, v + on[1] * half, y))
    for a, b in zip(rings, rings[1:]):
        for k in range(SIDES):
            bm.faces.new((a[k], a[(k + 1) % SIDES], b[(k + 1) % SIDES], b[k]))
    for k in range(SIDES):
        bm.faces.new((rings[-1][k], rings[-1][(k + 1) % SIDES], tip))
    twin = {v: v if v in rings[0] else bm.verts.new((-v.co.x, v.co.y, v.co.z)) for v in list(bm.verts)}
    for f in list(bm.faces):
        bm.faces.new([twin[v] for v in reversed(f.verts)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    open_edges = sum(1 for e in bm.edges if len(e.link_faces) != 2)
    print(f"[make] {len(rings)} slices a side, {open_edges} edges that are not between two faces")
    me = bpy.data.meshes.new("FakeMoustache")
    bm.to_mesh(me)
    bm.free()
    moustache = bpy.data.objects.new("FakeMoustache", me)
    bpy.context.scene.collection.objects.link(moustache)
    ds.set_materials(moustache, [rubber(ds, "Black", BLACK, "#7a7a7a", 0.10, 0.55)])
    ds.smooth(moustache, 50)
    ds.unwrap_weighted(moustache, lambda face: 0.45 if face.normal.y > 0.7 else 1.0, size=TEX_SIZE)
    return moustache
