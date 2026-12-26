"""The round vault door, from Reference Images/map/vault_door.png: 13.4 studs across, wheel side to the front (-Y).

    py -3 Art/kit/make.py VaultDoor [--bake]

Two meshes on one set of maps: Door (steel, brass rim, bolts, hinge) and Wheel, so the game can spin the wheel
first. The origin is the middle of the circle. The door turns on PIN and folds back flat against the wall.
Its frame is VaultFrame.py, which reads its sizes from here. Sizes below are drawn at 11.2 across; build() makes
everything SCALE times bigger, so the guards (8 studs at foot height) fit through the frame.
"""
import math

PREVIEW_RES = (820, 780)
VIEWS = {"front": (0, -1, 0), "side": (1, 0, 0), "back": (0, 1, 0), "threequarter": (-0.62, -1, 0.05)}

SCALE = 1.2
R = 5.6                                     # the steel disc; the sheet is 292 pixels from middle to edge
S = R / 292                                 # studs per pixel of the sheet
THICK = 1.5                                 # steel, front to back; its front is at y = 0
RIM_IN, RIM_OUT, RIM_FRONT = 198 * S, 285 * S, -0.29
BOLT_AT, BOLT_R = 245 * S, 0.50
CUT, RIM_CUT = 4.62, 4.55                   # disc and rim are cut straight here, where the hinge sits
PIN = (5.25, 0.66)                          # the hinge pin (x, y)
POINTS = {"HingePin": (PIN[0] * SCALE, PIN[1] * SCALE, 0.0), "WheelMiddle": (0.0, -0.75 * SCALE, 0.0)}

GOLD, STEEL, PANEL = range(3)


def arc(corner, before, after, radius, steps=3):
    """Rounds one corner of a profile."""
    def toward(p):
        d = math.dist(p, corner)
        k = min(radius, d * 0.49) / d
        return (corner[0] + (p[0] - corner[0]) * k, corner[1] + (p[1] - corner[1]) * k)

    a, b = toward(before), toward(after)
    return [tuple((1 - t) ** 2 * a[i] + 2 * t * (1 - t) * corner[i] + t * t * b[i] for i in (0, 1))
            for t in (k / steps for k in range(steps + 1))]


def profile(*points):
    """(radius, depth) corners; a third number rounds that corner by that much."""
    out = []
    for i, p in enumerate(points):
        if len(p) == 3 and 0 < i < len(points) - 1:
            out += arc(p[:2], points[i - 1][:2], points[i + 1][:2], p[2])
        else:
            out.append(p[:2])
    return out


def turned(ds, name, points, segs, middle=(0.0, 0.0), depth=0.0, mat=0):
    """Spins a profile round an axis that runs front to back through (x, z) = middle.
    A profile that starts and ends at radius 0 is a closed solid, any other is closed into a ring."""
    from mathutils import Vector
    solid = points[0][0] < 1e-6 and points[-1][0] < 1e-6
    use = points[1:-1] if solid else points + points[:1]
    rings = [[Vector((middle[0] + r * math.sin(2 * math.pi * i / segs), depth + y,
                      middle[1] + r * math.cos(2 * math.pi * i / segs))) for i in range(segs)] for r, y in use]
    ends = [Vector((middle[0], depth + p[1], middle[1])) for p in (points[0], points[-1])] if solid else (None, None)
    obj = ds.loft(name, rings, [mat] * (len(rings) - 1), start=ends[0], end=ends[1])
    if not solid:
        weld(obj)
    return obj


def weld(obj):
    """Joins the points that lie on each other (a ring's first and last row) and turns every face outward."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()


def cut(obj, x, mat):
    """Cuts off everything right of x and closes the cut."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    done = bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-4, plane_co=(x, 0, 0), plane_no=(1, 0, 0), clear_outer=True)
    edges = [e for e in done["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    for f in bmesh.ops.triangle_fill(bm, use_beauty=True, edges=edges)["geom"]:
        if isinstance(f, bmesh.types.BMFace):
            f.material_index = mat
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()


def drop(obj, test):
    """Deletes the faces that can never be seen."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if test(f.calc_center_median(), f.normal)], context="FACES")
    bm.to_mesh(obj.data)
    bm.free()


def bar(ds, name, a, b, radii, segs, mat, bevel=0.0):
    """A round bar from a to b; radii are (how far along 0..1, radius)."""
    from mathutils import Vector
    a, b = Vector(a), Vector(b)
    _, u, v = ds.frame(b - a)
    return ds.loft(name, [ds.ellipse_ring(a.lerp(b, t), u, v, r, r, segs) for t, r in radii], [mat] * (len(radii) - 1))


def knuckle(ds, name, low, high, r, mat, segs=20):
    """One piece of the hinge: a cylinder on the pin whose door side runs flat into the disc."""
    from mathutils import Vector
    def ring(z, inset):
        q, left = r - inset, RIM_CUT - 0.10
        turn = [(PIN[0] + q * math.sin(math.pi * k / segs), PIN[1] - q * math.cos(math.pi * k / segs)) for k in range(segs + 1)]
        return [Vector((x, y, z)) for x, y in [(left, PIN[1] - q)] + turn + [(left, PIN[1] + q)]]
    steps = [(0, 0.12), (0.035, 0.035), (0.12, 0)]
    rings = [ring(low + d, i) for d, i in steps] + [ring(high - d, i) for d, i in reversed(steps)]
    obj = ds.loft(name, rings, [mat] * (len(rings) - 1))
    drop(obj, lambda c, n: n.x < -0.9)                       # the end inside the door
    return obj


def dome(ds, name, middle, radius, height, depth, segs=16, mat=GOLD):
    """A bolt head: a short straight foot, then a dome towards the front."""
    foot = 0.05
    points = [(radius, 0.02), (radius, -foot)]
    for a in (22, 45, 67):
        points.append((radius * math.cos(math.radians(a)), -foot - (height - foot) * math.sin(math.radians(a))))
    points = [(0.0, 0.02)] + points + [(0.0, -height)]
    obj = turned(ds, name, points, segs, middle, depth, mat)
    drop(obj, lambda c, n: n.y > 0.9)
    return obj


def grow(obj):
    """From the drawn size to studs."""
    for v in obj.data.vertices:
        v.co *= SCALE
    obj.data.update()


def paints(ds):
    """Brass and two steels with the sheet's painted light: brighter where a face looks up, deeper where it looks
    down, a crease line where parts meet, a light line on edges. Only up and down count, so it stays right while
    the door swings, and the wheel looks the same after every sixth of a turn."""
    def paint(name, down, flat, up, line, crease, rough, reach):
        g = ds.Graph(name)
        tone = g.ramp(g.maprange(g.nz, -1.0, 1.0), [(0.05, down), (0.42, flat), (0.56, flat), (0.80, up), (1.0, up)])
        tone = g.mix(tone, up, g.maprange(g.z, -R * SCALE, R * SCALE, 0.0, 0.30))
        tone = g.mix(tone, line, g.math("MULTIPLY", g.edge(0.05), 0.75))
        ao = g.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 32
        ao.inputs["Distance"].default_value = reach
        # bright again where there is no light at all, so buried faces do not bleed dark along the joins
        shade = g.ramp(ao.outputs["AO"], [(0.0, "#ffffff"), (0.04, "#ffffff"), (0.12, crease), (0.45, crease), (0.80, "#ffffff")])
        return g.finish(g.mix(tone, shade, 1.0, "MULTIPLY"), rough)

    return [paint("Gold", "#d07800", "#ffb400", "#ffd012", "#ffe040", "#bf8434", 0.30, 0.32),
            paint("Steel", "#4b5c74", "#7387a2", "#9bb1cd", "#b4c6dc", "#7d8390", 0.40, 0.45),
            paint("Panel", "#46546a", "#5c6d85", "#788ca6", "#93a7c0", "#8a8f9c", 0.45, 0.70)]


def build(out_dir):
    import dsart as ds  # inside build(): make.py loads this file outside Blender first

    # ---- the steel disc: raised middle in front, a groove round the back
    disc = turned(ds, "Disc", profile((0, -0.05), (2.50, -0.05), (2.60, 0.07), (2.70, 0.0), (RIM_IN + 0.1, 0.0), (R, 0.0, 0.16), (R, THICK, 0.16),
                                      (3.70, THICK), (3.59, THICK - 0.11), (3.48, THICK), (0, THICK)), 72, mat=STEEL)
    cut(disc, CUT, STEEL)
    for f in disc.data.polygons:
        if f.center.y < 0.2 and math.hypot(f.center.x, f.center.z) < RIM_IN + 0.3:
            f.material_index = PANEL
    rim = turned(ds, "Rim", profile((RIM_IN, 0.02), (RIM_IN, RIM_FRONT, 0.13), (RIM_OUT, RIM_FRONT, 0.16),
                                    (RIM_OUT, 0.02)), 72, mat=GOLD)
    cut(rim, RIM_CUT, GOLD)
    drop(rim, lambda c, n: n.y > 0.9)
    bolts = [dome(ds, f"Bolt{i}", (BOLT_AT * math.sin(math.radians(30 * i)), BOLT_AT * math.cos(math.radians(30 * i))),
                  BOLT_R, 0.36, RIM_FRONT) for i in range(12) if i != 3]      # the hinge takes the 3 o'clock place

    # ---- hinge: brass at both ends, two steel knuckles between, a hair apart
    px = lambda row: (353 - row) * S
    knuckles = []
    for i, (top, low, r, mat) in enumerate(((187, 266, 0.75, GOLD), (267.5, 351, 0.66, STEEL), (353, 440, 0.66, STEEL),
                                            (441.5, 519, 0.75, GOLD))):
        knuckles.append(knuckle(ds, f"Knuckle{i}", px(low), px(top), r, mat))
    pin = knuckle(ds, "Pin", px(510), px(196), 0.63, STEEL, segs=10)     # closes the gaps between the knuckles
    drop(pin, lambda c, n: abs(n.z) > 0.3)

    # ---- wheel
    hub = turned(ds, "Hub", profile((0, 0.02), (0.96, 0.02), (1.17, -0.42, 0.2), (1.17, -0.92, 0.25),
                                    (0.94, -1.19, 0.12), (0.70, -1.21), (0.67, -1.46, 0.10), (0, -1.46)), 32, mat=GOLD)
    drop(hub, lambda c, n: n.y > 0.9)
    parts = [hub]
    y = -0.79
    for i in range(6):
        way = (math.sin(math.radians(60 * i)), math.cos(math.radians(60 * i)))
        spot = lambda d: (way[0] * d, y, way[1] * d)
        parts.append(bar(ds, f"Spoke{i}", spot(0.95), spot(2.6),
                         [(0, 0.31), (1, 0.28)], 14, GOLD))
        drop(parts[-1], lambda c, n, w=way: abs(c.x * w[0] + c.z * w[1] - 0.95) < 1e-3 or abs(c.x * w[0] + c.z * w[1] - 2.6) < 1e-3)
        knob = [(0.0, 0.54)] + [(0.54 * math.sin(math.pi * k / 9), 0.54 * math.cos(math.pi * k / 9)) for k in range(1, 9)]
        parts.append(turned(ds, f"Knob{i}", knob + [(0.0, -0.54)], 18, (way[0] * 148 * S, way[1] * 148 * S), y, GOLD))
    body_parts = [disc, rim, pin] + bolts + knuckles
    mats = paints(ds)
    for o in parts + body_parts:
        ds.set_materials(o, mats)
    wheel = ds.join(parts, "WheelPart")
    ds.mark_piece(wheel, 1)
    body = ds.join(body_parts, "Body")
    ds.mark_piece(body, 0)
    door = ds.join([body, wheel], "Door")
    door["pieces"] = "Wheel"
    ds.smooth(door, 38)
    grow(door)
    return door
