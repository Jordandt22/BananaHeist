"""The shop's black boots: rounded toes, padded cuffs, thick notched soles and two yellow lace bars.

    py -3 Art/kit/make.py Boots [--bake]
    blender -b --factory-startup -P Art/kit/shoe_fit.py -- Boots        on the monkey, standing, walking, running, crouching

Measured from Vault/Reference Images/gear/boots.png and shaped round the bare feet of the finished monkey (out/Monkey/
Monkey.glb, 4 studs tall), which stay inside: the boots have to hide them. The front is -y and the floor is z = 0. The left
boot (+x) is built, the right one is its mirror image with the same UVs, so both share one set of maps.
"""
import math

TEX_SIZE = 512
PREVIEW_RES = (900, 720)
VIEWS = {"front": (0, -1, 0.24), "side": (1, 0, 0.24), "back": (0, 1, 0.24), "threequarter": (0.75, -1, 0.42)}

UPPER, CUFF, SOLE, LACE, INSIDE = "#1f1f21", "#141416", "#0e0e10", "#ffc400", "#060607"

# height, middle, half width, front, back. The toe is a dome of its own, so there is a dip where the laces' slope begins
TOE = [(0.13, 0.532, 0.396, -0.770, 0.10), (0.21, 0.532, 0.406, -0.785, 0.10), (0.28, 0.532, 0.403, -0.783, 0.09), (0.345, 0.530, 0.386, -0.762, 0.06),
       (0.415, 0.528, 0.342, -0.706, 0.00), (0.463, 0.524, 0.270, -0.622, -0.09), (0.490, 0.520, 0.165, -0.520, -0.22)]
SHAFT = [(0.13, 0.532, 0.392, -0.555, 0.390), (0.21, 0.532, 0.402, -0.555, 0.396), (0.28, 0.530, 0.396, -0.550, 0.391), (0.35, 0.516, 0.382, -0.530, 0.388),
         (0.42, 0.496, 0.366, -0.505, 0.382), (0.48, 0.476, 0.350, -0.480, 0.377), (0.54, 0.462, 0.334, -0.442, 0.366), (0.60, 0.455, 0.312, -0.394, 0.345),
         (0.68, 0.452, 0.288, -0.340, 0.314)]
SOLE_MID, SOLE_HALF, SOLE_FRONT, SOLE_BACK, SOLE_TOP = 0.533, 0.433, -0.820, 0.428, 0.212
FLOOR = -0.008                                   # a hair under the bare foot, which stands on 0
RISE = {"front": (-0.50, 0.042), "back": (0.20, 0.022)}         # the tread lifts off the floor from here on, by this much at the end
SQUARE = 2.7                                     # how boxy the sole is, seen from above: 2 is an oval
NOTCH = {"half": 0.050, "top": 0.104, "deep": 0.050}
NOTCHES = [(-1, -0.18), (-1, 0.19), (1, -0.20), (1, 0.19)]      # front and back: which end, and how far from the middle
SIDE_NOTCHES = [-0.555, -0.195, 0.150]                          # along both sides
CUFF_MID, CUFF_IN, CUFF_OUT = (0.446, -0.006), (0.198, 0.228), (0.376, 0.418)      # half sizes across and along
CUFF_LOW, CUFF_TOP = 0.515, 0.760
LACES = [(-0.415, 0.590), (-0.466, 0.512)]       # where each bar crosses the middle: y, z
LACE_HALF, LACE_R = 0.166, 0.043


def monkey(ds):
    """The monkey, to see how the boots sit."""
    import os

    import bpy
    before = set(bpy.data.objects)
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    bpy.ops.import_scene.gltf(filepath=os.path.join(here, "out", "Monkey", "Monkey.glb"))
    return [o for o in bpy.data.objects if o not in before and o.type == "MESH"]


def outline(n=720):
    """The sole's edge from above, evenly spaced along it: points and outward directions, from the front round over +x."""
    import numpy as np

    mid, half = (SOLE_FRONT + SOLE_BACK) / 2, (SOLE_BACK - SOLE_FRONT) / 2
    t = np.linspace(0, 2 * math.pi, 20001)
    s, c = np.sin(t), -np.cos(t)
    P = np.c_[SOLE_MID + SOLE_HALF * np.sign(s) * np.abs(s) ** (2 / SQUARE), mid + half * np.sign(c) * np.abs(c) ** (2 / SQUARE)]
    far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    at = np.linspace(0, far[-1], n, endpoint=False)
    P = np.c_[np.interp(at, far, P[:, 0]), np.interp(at, far, P[:, 1])]
    d = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    return P, np.c_[-d[:, 1], d[:, 0]] * (1 if (d[0] @ np.array([1, 0])) < 0 else -1) * -1


def sole(ds):
    """A thick plate whose lower edge has notches. Every notch is two doubled columns: one follows the edge, its twin
    goes in under the notch's roof; above the roof the two are welded."""
    import bmesh
    import numpy as np
    from mathutils import Vector

    P, N = outline()
    middle = P.mean(0)
    if ((P - middle) * N).sum(1).mean() < 0:
        N = -N
    n, step = len(P), float(np.linalg.norm(P[1] - P[0]))
    spots = [int(np.argmin(np.hypot(P[:, 0] - (SOLE_MID + x), P[:, 1] - (SOLE_FRONT if end < 0 else SOLE_BACK)))) for end, x in NOTCHES]
    spots += [int(np.argmin(np.hypot(P[:, 0] - (SOLE_MID + s * SOLE_HALF), P[:, 1] - y))) for s in (1, -1) for y in SIDE_NOTCHES]
    spots.sort()
    half = round(NOTCH["half"] / step)
    columns = []                                             # (index on the outline, in a notch?, how arched)
    for k, spot in enumerate(spots):
        columns += [(spot - half, 0, 0), (spot - half, 1, 0), (spot - half // 2, 1, 1), (spot + half // 2, 1, 1), (spot + half, 1, 0), (spot + half, 0, 0)]
        after = spots[(k + 1) % len(spots)] + (n if k + 1 == len(spots) else 0)
        gap = after - spot - 2 * half
        parts = max(2, round(gap * step / 0.105))
        columns += [(spot + half + round(gap * i / parts), 0, 0) for i in range(1, parts)]
    top, low, deep = NOTCH["top"], FLOOR, NOTCH["deep"]

    def lift(y):
        """How far the tread is off the floor here."""
        out = 0.0
        for end, (start, much) in RISE.items():
            t = min(1.0, max(0.0, (y - start) / ((SOLE_FRONT if end == "front" else SOLE_BACK) - start)))
            out += much * t * t * (3 - 2 * t)
        return out
    rings = []
    for inset, z, inside in ((0.075, SOLE_TOP, None), (0.030, SOLE_TOP, None), (0.009, SOLE_TOP - 0.010, None),
                             (0.0, SOLE_TOP - 0.034, None), (0.0, top + 0.012, "roof"), (0.003, 0.050, (deep * 0.80, top - 0.012)),
                             (0.008, low + 0.020, (deep, 0.045)), (0.028, low, (deep + 0.006, low)), (0.150, low, None), (0.270, low, None)):
        ring = []
        for at, notched, arched in columns:
            p, d = P[at % n], N[at % n]
            i, h = inset, z
            if inside == "roof":
                h = z + (0.010 if arched else -0.022)
            elif inside and notched:
                i, h = inside
            q = p - d * i
            ring.append(Vector((q[0], q[1], h + lift(q[1]) * min(1.0, max(0.0, (top - h) / (top - low))))))
        rings.append(ring)
    plate = ds.loft("Sole", rings, start=None, end=(SOLE_MID, middle[1], low))
    bm = bmesh.new()
    bm.from_mesh(plate.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if min(bm.faces, key=lambda f: f.calc_center_median().z).normal.z > 0:       # its underside has to look down
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.to_mesh(plate.data)
    bm.free()
    return plate


def cloth(ds, name, color, dark, reach, rough, light=None):
    """Plain black or yellow, darker in its folds. `light` is a softer black where the surface looks up."""
    g = ds.Graph(name)
    if light:
        color = g.mix(color, light, g.maprange(g.nz, 0.15, 0.95))
    ao = g.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 32
    ao.inputs["Distance"].default_value = reach
    shade = g.ramp(ao.outputs["AO"], [(0.0, "#ffffff"), (0.03, "#ffffff"), (0.25, dark), (0.80, "#ffffff"), (1.0, "#ffffff")])
    g.bsdf.inputs["Specular IOR Level"].default_value = 0.35
    return g.finish(g.mix(color, shade, 1.0, "MULTIPLY"), rough)


def build(out_dir):
    import bmesh
    import bpy
    import numpy as np
    from mathutils import Vector

    import dsart as ds
    import sdfmesh as sm
    from human import Field, quads, smin, stack

    toe, shaft = stack(TOE, p=2.55, k=0.03), stack(SHAFT, p=2.45, k=0.03)
    shoe_f = Field(lambda P: smin(toe(P), shaft(P), 0.055), (0.02, -0.9, 0.05), (1.04, 0.5, 0.78), sym=False)

    # ---- the shoe, without what the sole and the cuff hide
    shoe = quads("Shoe", shoe_f, 880, 0, h=0.026, tries=2)
    bm = bmesh.new()
    bm.from_mesh(shoe.data)
    hidden = [f for f in bm.faces if max(v.co.z for v in f.verts) < SOLE_TOP - 0.020 or min(v.co.z for v in f.verts) > 0.645]
    bmesh.ops.delete(bm, geom=hidden, context="FACES")
    bm.to_mesh(shoe.data)
    bm.free()

    # ---- the padded cuff: a fat ring, and its lining down to a dark floor
    turns = [2 * math.pi * i / 32 for i in range(32)]
    middle, high = (CUFF_LOW + CUFF_TOP) / 2, (CUFF_TOP - CUFF_LOW) / 2

    def ring(across, along, z):
        """Not quite an oval: with its corners filled the shin stays behind the cuff when the leg leans forward."""
        fill = lambda v: math.copysign(abs(v) ** (2 / 2.4), v)
        return [Vector((CUFF_MID[0] + across * fill(math.sin(a)), CUFF_MID[1] - along * fill(math.cos(a)), z)) for a in turns]
    rings = []
    for deg in (-78, -50, -22, 6, 34, 62, 90, 118, 146, 176):
        t = math.radians(deg)
        c = math.copysign(abs(math.cos(t)) ** 0.86, math.cos(t))                 # a little fuller than an oval
        mid, fat = [(i + o) / 2 for i, o in zip(CUFF_IN, CUFF_OUT)], [(o - i) / 2 for i, o in zip(CUFF_IN, CUFF_OUT)]
        rings.append(ring(mid[0] + fat[0] * c, mid[1] + fat[1] * c, middle + high * math.sin(t)))
    padded = len(rings) - 1
    rings.append(ring(CUFF_IN[0] + 0.004, CUFF_IN[1] + 0.004, 0.560))
    cuff = ds.loft("Cuff", rings, mats=[0] * padded + [1], start=None, end=(CUFF_MID[0], CUFF_MID[1], 0.560))
    if max(cuff.data.polygons, key=lambda p: p.center.z).normal.z < 0:
        cuff.data.flip_normals()

    # ---- the tongue, a flat pad standing on the front of the cuff, above the laces
    tongue_f = Field(sm.Box((0.458, -0.394, 0.694), (0.138, 0.055, 0.050), rr=0.046, axis=(0, -0.97, 0.24)), (0.2, -0.6, 0.45), (0.7, -0.2, 0.85), sym=False)
    tongue = quads("Tongue", tongue_f, 110, 0, h=0.014, tries=2)

    # ---- two lace bars, laid over the slope
    bars = []
    for k, (y, z) in enumerate(LACES):
        s = np.linspace(-1, 1, 9)
        mid = np.interp(z, [r[0] for r in SHAFT], [r[1] for r in SHAFT])
        line = np.c_[mid + s * LACE_HALF, y + 0.125 * s * s, z - 0.062 * s * s]
        on = shoe_f.project(line, 6)
        out = np.stack([(shoe_f(on + e) - shoe_f(on - e)) / 0.004 for e in np.eye(3) * 0.002], 1)
        out /= np.linalg.norm(out, axis=1)[:, None]
        on = on + out * LACE_R * (0.95, 0.60)[k]
        path = [Vector(p) for p in np.stack([np.polyval(np.polyfit(s, on[:, i], 2), s) for i in range(3)], 1)]     # one clean bend
        ends = []
        for i, j in ((0, 1), (-1, -2)):                      # round ends
            d = (path[i] - path[j]).normalized()
            ends.append([path[i] + d * LACE_R * math.sin(math.radians(a)) for a in (38, 68)])
        r = [LACE_R * math.cos(math.radians(a)) for a in (68, 38)]
        full = ends[0][::-1] + path + ends[1]
        sizes = r + [LACE_R] * len(path) + r[::-1]
        sides = [Vector(out[0])] * 2 + [Vector(o) for o in out] + [Vector(out[-1])] * 2
        d0, d1 = (path[0] - path[1]).normalized(), (path[-1] - path[-2]).normalized()
        bars.append(ds.sweep(f"Lace{k}", full, sides, lambda i, sizes=sizes: ds.circle_profile(sizes[i], 10),
                             start=path[0] + d0 * LACE_R, end=path[-1] + d1 * LACE_R))

    bottom = sole(ds)
    mats = [cloth(ds, "Upper", UPPER, "#7c7c7e", 0.16, 0.62, "#38383b"), cloth(ds, "CuffCloth", CUFF, "#7c7c7e", 0.14, 0.75, "#1d1d20"),
            cloth(ds, "Inside", INSIDE, "#ffffff", 0.1, 0.95), cloth(ds, "Rubber", SOLE, "#77777a", 0.10, 0.70, "#151517"),
            cloth(ds, "Laces", LACE, "#d08a00", 0.10, 0.60)]
    ds.set_materials(shoe, mats[:1])
    ds.set_materials(cuff, mats[1:3])
    ds.set_materials(tongue, mats[1:2])
    ds.set_materials(bottom, mats[3:4])
    for b in bars:
        ds.set_materials(b, mats[4:5])
    left = ds.join([shoe, cuff, tongue, bottom, *bars], "LeftFoot")
    ds.smooth(left, 50)

    names = [m.name for m in left.data.materials]

    def detail(face):
        kind = names[face.material_index]
        if kind == "Inside" or (kind == "Rubber" and face.normal.z < -0.7):
            return 0.25
        return 1.15 if kind == "Laces" else 1.0
    ds.unwrap_weighted(left, detail, size=TEX_SIZE)

    # ---- the right boot: the same mesh mirrored, with the left one's maps
    right = bpy.data.objects.new("RightFoot", left.data.copy())
    right.data.name = "RightFoot"                            # Roblox names the parts after the meshes
    bpy.context.scene.collection.objects.link(right)
    bm = bmesh.new()
    bm.from_mesh(right.data)
    for v in bm.verts:
        v.co.x = -v.co.x
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.to_mesh(right.data)
    bm.free()
    right["custom_uv"] = True
    right["maps_from"] = "LeftFoot"
    return [left, right]
