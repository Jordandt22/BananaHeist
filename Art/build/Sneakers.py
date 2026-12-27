"""The shop's white sneakers: round toes, two fat lace bars, a low padded rim, a yellow stripe round the heel, thick soles.

    py -3 Art/kit/make.py Sneakers [--bake]
    blender -b --factory-startup -P Art/kit/shoe_fit.py -- Sneakers     on the monkey, standing, walking, running, crouching

Measured from Vault/Reference Images/gear/sneakers.png and shaped round the bare feet of the finished monkey (out/Monkey/
Monkey.glb, 4 studs tall), which stay inside. The footprint is that of Boots.py, whose soles never touch. The front is -y and
the floor is z = 0. The left shoe (+x) is built, the right one is its mirror image with the same UVs and maps.
"""
import math

TEX_SIZE = 512
PREVIEW_RES = (900, 720)
VIEWS = {"front": (0, -1, 0.24), "side": (1, 0, 0.24), "back": (0, 1, 0.24), "threequarter": (0.75, -1, 0.42)}

WHITE, STRIPE, SOLE, TREAD, INSIDE = "#e9e9ec", "#ffd800", "#efece2", "#9c9ea6", "#9a9ba1"

# height, middle, half width, front, back
TOE = [(0.13, 0.532, 0.398, -0.775, 0.10), (0.21, 0.532, 0.408, -0.791, 0.10), (0.28, 0.532, 0.405, -0.792, 0.09), (0.345, 0.530, 0.389, -0.775, 0.06),
       (0.41, 0.528, 0.350, -0.733, 0.00), (0.460, 0.524, 0.275, -0.665, -0.09), (0.490, 0.520, 0.175, -0.575, -0.22)]
SHAFT = [(0.13, 0.532, 0.394, -0.555, 0.398), (0.21, 0.532, 0.404, -0.570, 0.405), (0.28, 0.530, 0.402, -0.605, 0.406), (0.35, 0.516, 0.390, -0.640, 0.403),
         (0.42, 0.496, 0.366, -0.655, 0.390), (0.48, 0.470, 0.334, -0.630, 0.370), (0.54, 0.446, 0.298, -0.566, 0.338), (0.59, 0.434, 0.262, -0.512, 0.298),
         (0.63, 0.432, 0.235, -0.468, 0.265)]
SOLE_MID, SOLE_HALF, SOLE_FRONT, SOLE_BACK, SQUARE = 0.533, 0.433, -0.824, 0.430, 2.45
FLOOR = -0.008                                   # a hair under the bare foot, which stands on 0
SOLE_TOP = [(-0.83, 0.232), (-0.72, 0.208), (-0.56, 0.188), (-0.35, 0.190), (-0.15, 0.214), (0.05, 0.246), (0.25, 0.280), (0.44, 0.300)]
TREAD_TOP = 0.056                                # the grey layer
RISE = {"front": (-0.26, 0.062), "back": (0.12, 0.020)}         # the sole lifts off the floor from here on, by this much at the end
# the stripe's upper edge: from the sole beside the toe, back and up, and level round the heel
EDGE = [(-0.722, 0.16), (-0.698, 0.228), (-0.655, 0.274), (-0.590, 0.303), (-0.48, 0.322), (-0.30, 0.338), (-0.10, 0.364), (0.08, 0.404), (0.24, 0.446),
        (0.36, 0.474), (0.42, 0.482)]
RIM_MID, RIM_HALF, RIM_R = (0.425, -0.006), (0.268, 0.296), 0.058
RIM_Z = [(-0.32, 0.612), (-0.20, 0.588), (-0.02, 0.576), (0.12, 0.588), (0.24, 0.618), (0.32, 0.640)]
LACES = [0.474, 0.576]                           # how high each bar crosses the middle; its ends lie LACE_DROP lower
LACE_HALF, LACE_R, LACE_DROP = 0.182, 0.067, 0.018
TONGUE = (0.446, -0.388, 0.668), (0.212, 0.126, 0.148)         # a ball: its middle and its half sizes


def outline(n):
    """The sole's edge from above, evenly spaced along it: points and outward directions."""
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
    N = np.c_[-d[:, 1], d[:, 0]]
    return P, N if ((P - P.mean(0)) * N).sum(1).mean() > 0 else -N


def sole(ds, top):
    """One smooth thick plate, off-white with a grey layer below; a shallow groove parts them."""
    from mathutils import Vector

    P, N = outline(50)

    def lift(y):
        out = 0.0
        for end, (start, much) in RISE.items():
            t = min(1.0, max(0.0, (y - start) / ((SOLE_FRONT if end == "front" else SOLE_BACK) - start)))
            out += much * t ** 2.4
        return out
    rings = []
    # inset, how far up between the groove and the sole's top (None: height above the floor), and an offset or that height
    for inset, part, more in ((0.075, 1, 0.0), (0.034, 1, 0.0), (0.011, 1, -0.011), (0.0, 1, -0.036), (-0.003, 0.42, 0.0), (0.0, 0, 0.016),
                              (0.009, 0, 0.003), (0.009, None, TREAD_TOP - 0.003), (0.003, None, TREAD_TOP - 0.014), (0.008, None, 0.016), (0.028, None, 0.0),
                              (0.150, None, 0.0), (0.300, None, 0.0)):
        ring = []
        for p, d in zip(P, N):
            q = p - d * inset
            low = FLOOR + lift(q[1])
            z = low + more if part is None else (low + TREAD_TOP) * (1 - part) + top(p[1]) * part + more
            ring.append(Vector((q[0], q[1], z)))
        rings.append(ring)
    grey = 7                                                 # from this ring on
    plate = ds.loft("Sole", rings, mats=[0 if i < grey else 1 for i in range(len(rings))], start=None, end=(SOLE_MID, P[:, 1].mean(), FLOOR))
    if min(plate.data.polygons, key=lambda p: p.center.z).normal.z > 0:
        plate.data.flip_normals()
    return plate


def cut_along(bm, g):
    """Splits the faces along g = 0, so a colour can end there with a clean edge. Points near the line move onto it."""
    import bmesh

    for v in bm.verts:                                       # no slivers: a point very near slides along its nearest crossing edge
        near = None
        for e in v.link_edges:
            o = e.other_vert(v)
            if g(v.co) * g(o.co) < 0:
                lo, hi = 0.0, 1.0
                for _ in range(20):
                    t = (lo + hi) / 2
                    lo, hi = (t, hi) if g(v.co.lerp(o.co, t)) * g(v.co) > 0 else (lo, t)
                if lo < 0.22 and (near is None or lo < near[0]):
                    near = (lo, v.co.lerp(o.co, (lo + hi) / 2))
        if near:
            v.co = near[1]
    on = {v for v in bm.verts if abs(g(v.co)) < 1e-4}
    for e in [e for e in bm.edges if not (set(e.verts) & on) and g(e.verts[0].co) * g(e.verts[1].co) < 0]:
        a, b = e.verts
        lo, hi, sign = 0.0, 1.0, g(a.co)
        for _ in range(24):
            t = (lo + hi) / 2
            lo, hi = (t, hi) if g(a.co.lerp(b.co, t)) * sign > 0 else (lo, t)
        on.add(bmesh.utils.edge_split(e, a, (lo + hi) / 2)[1])
    for f in bm.faces[:]:
        pair = [v for v in f.verts if v in on]
        if len(pair) == 2 and not any(set(e.verts) == set(pair) for e in f.edges):
            bmesh.utils.face_split(f, pair[0], pair[1])


def cloth(ds, name, color, dark, reach, rough, light=None):
    """A plain colour, darker in its folds. `light` is the colour where the surface looks up."""
    g = ds.Graph(name)
    if light:
        color = g.mix(color, light, g.maprange(g.nz, 0.10, 0.90))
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
    from human import Field, pchip, quads, smin, stack

    sole_top, edge, rim_z = (pchip(*zip(*line)) for line in (SOLE_TOP, EDGE, RIM_Z))
    toe, shaft = stack(TOE, p=2.3, k=0.03), stack(SHAFT, p=2.4, k=0.03)
    shoe_f = Field(lambda P: smin(toe(P), shaft(P), 0.07), (0.02, -0.9, 0.05), (1.04, 0.5, 0.74), sym=False)

    # ---- the upper, without what the sole and the rim hide; the stripe's edge is cut into it
    shoe = quads("Shoe", shoe_f, 840, 0, h=0.026, tries=2)
    bm = bmesh.new()
    bm.from_mesh(shoe.data)

    def above(p):
        """Over 0 inside the ankle's opening, a bit under the rim's middle and higher. Before it the slope goes on under the tongue."""
        far = (abs(p.x - RIM_MID[0]) / RIM_HALF[0]) ** 2.4 + (abs(p.y - RIM_MID[1]) / RIM_HALF[1]) ** 2.4
        return min(p.z - float(rim_z(p.y)) + 0.030, 0.15 * (1.03 - far))
    cut_along(bm, above)
    hidden = [f for f in bm.faces if all(v.co.z < sole_top(v.co.y) - 0.020 for v in f.verts) or above(f.calc_center_median()) > 0]
    bmesh.ops.delete(bm, geom=hidden, context="FACES")
    line = lambda p: p.z - float(edge(p.y))
    cut_along(bm, line)
    for f in bm.faces:
        f.material_index = 1 if line(f.calc_center_median()) < 0 else 0
    bm.to_mesh(shoe.data)
    bm.free()

    # ---- the padded rim: a tube round the ankle that rises to the heel, and its lining down to a dark floor
    turns = [2 * math.pi * i / 32 for i in range(32)]
    fill = lambda v: math.copysign(abs(v) ** (2 / 2.4), v)

    def ring(wider, up, flat=None):
        out = []
        for a in turns:
            y = RIM_MID[1] - RIM_HALF[1] * fill(math.cos(a))
            out.append(Vector((RIM_MID[0] + (RIM_HALF[0] + wider) * fill(math.sin(a)), RIM_MID[1] - (RIM_HALF[1] + wider) * fill(math.cos(a)),
                               float(rim_z(y)) + up if flat is None else flat)))
        return out
    rings = [ring(RIM_R * math.cos(math.radians(d)), RIM_R * math.sin(math.radians(d))) for d in (-125, -80, -52, -24, 4, 32, 60, 88, 118, 148, 180)]
    padded = len(rings) - 1
    rings.append(ring(-RIM_R + 0.004, 0, 0.470))
    rim = ds.loft("Rim", rings, mats=[0] * padded + [1], start=None, end=(RIM_MID[0], RIM_MID[1], 0.470))
    if max(rim.data.polygons, key=lambda p: p.center.z).normal.z < 0:
        rim.data.flip_normals()

    # ---- the tongue, a round pad standing up before the ankle
    at, half = TONGUE
    ball = lambda P: (np.linalg.norm((P - at) / half, axis=1) - 1) * min(half)
    tongue = quads("Tongue", Field(ball, tuple(c - 0.25 for c in at), tuple(c + 0.25 for c in at), sym=False), 170, 0, h=0.018, tries=2)

    # ---- two fat lace bars, laid over the slope
    bars = []
    for k, z in enumerate(LACES):
        s = np.linspace(-1, 1, 9)
        mid = np.interp(z, [r[0] for r in SHAFT], [r[1] for r in SHAFT])
        reach = np.linspace(-0.95, 0.10, 1051)               # from the front, how far back the shoe begins there
        on = []
        for x, h in zip(mid + s * LACE_HALF, z - LACE_DROP * s * s):
            inside = shoe_f(np.c_[np.full(len(reach), x), reach, np.full(len(reach), h)]) < 0
            on.append((x, reach[inside.argmax()], h))
        on = np.array(on)
        out = np.stack([(shoe_f(on + e) - shoe_f(on - e)) / 0.004 for e in np.eye(3) * 0.002], 1)
        out /= np.linalg.norm(out, axis=1)[:, None]
        on = on + out * LACE_R * (0.85 - 0.65 * s * s)[:, None]         # the ends sink in
        on[:, 1:] = (on[:, 1:] + on[::-1, 1:]) / 2           # level, though the ankle leans inward
        path = [Vector(p) for p in np.stack([np.polyval(np.polyfit(s, on[:, i], 2), s) for i in range(3)], 1)]     # one clean bend
        ends = []
        for i, j in ((0, 1), (-1, -2)):                      # round ends
            d = (path[i] - path[j]).normalized()
            ends.append([path[i] + d * LACE_R * math.sin(math.radians(a)) for a in (30, 62)])
        r = [LACE_R * math.cos(math.radians(a)) for a in (62, 30)]
        full = ends[0][::-1] + path + ends[1]
        sizes = r + [LACE_R] * len(path) + r[::-1]
        sides = [Vector(out[0])] * 2 + [Vector(o) for o in out] + [Vector(out[-1])] * 2
        d0, d1 = (path[0] - path[1]).normalized(), (path[-1] - path[-2]).normalized()
        bars.append(ds.sweep(f"Lace{k}", full, sides, lambda i, sizes=sizes: ds.circle_profile(sizes[i], 12),
                             start=path[0] + d0 * LACE_R, end=path[-1] + d1 * LACE_R))

    bottom = sole(ds, lambda y: float(sole_top(y)))
    upper = cloth(ds, "Upper", WHITE, "#b0b1b9", 0.13, 0.60, "#f4f4f6")
    mats = {"Upper": upper, "Stripe": cloth(ds, "Stripe", STRIPE, "#d9a400", 0.08, 0.55), "Inside": cloth(ds, "Inside", INSIDE, "#ffffff", 0.1, 0.95),
            "Rubber": cloth(ds, "Rubber", SOLE, "#b3aea2", 0.09, 0.60), "Tread": cloth(ds, "Tread", TREAD, "#7c7e86", 0.05, 0.75)}
    ds.set_materials(shoe, [mats["Upper"], mats["Stripe"]])
    ds.set_materials(rim, [mats["Upper"], mats["Inside"]])
    ds.set_materials(tongue, [mats["Upper"]])
    ds.set_materials(bottom, [mats["Rubber"], mats["Tread"]])
    for b in bars:
        ds.set_materials(b, [mats["Upper"]])
    left = ds.join([shoe, rim, tongue, bottom, *bars], "LeftFoot")
    ds.smooth(left, 50)

    names = [m.name for m in left.data.materials]

    def detail(face):
        kind = names[face.material_index]
        if kind == "Inside" or (kind == "Tread" and face.normal.z < -0.7):
            return 0.25
        return {"Upper": 1.0, "Stripe": 1.001, "Rubber": 1.002, "Tread": 1.003}[kind]        # not equal: each colour gets patches of its own, so its edge stays clean
    ds.unwrap_weighted(left, detail, size=TEX_SIZE)

    # ---- the right shoe: the same mesh mirrored, with the left one's maps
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
