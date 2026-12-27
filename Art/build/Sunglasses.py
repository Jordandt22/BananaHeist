"""The shop's sunglasses: a thick rounded black frame, dark lenses with one painted highlight each, and thick arms that
go over the ears and hook down behind them.

    py -3 Art/kit/make.py Sunglasses [--bake]
    py -3 Art/kit/hat_fit.py Sunglasses         on the monkey with its bandana, close up

Outlines measured from Vault/Reference Images/gear/sunglasses.png, in pixels from its middle; placed as in
sunglasses_preview.png on the finished monkey (out/Monkey/Monkey.glb, 4 studs tall), so they scale with the monkey.
The front is -y. The frame and its lenses are one closed shell, one half built and the other mirrored.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

TEX_SIZE = 512
PREVIEW_RES = (900, 800)
VIEWS = {"front": (0, -1, 0.03), "side": (1, 0, 0.03), "back": (0, 1, 0.03), "threequarter": (0.62, -1, 0.42)}

BLACK, LENS, SHINE = "#0b0b0b", "#292b2f", "#85868b"

SX, SZ = 0.00218, 0.00202                        # studs per pixel; a little wider than the sheet, like the preview, for the eyes
TOP_Z = 3.280                                    # the frame's top; its foot is 251 pixels lower, just above the muzzle
MID_Y, WRAP = -0.692, 0.160                      # the middle of its thickness in front of the nose; its ends go back this much, round the face
HALF = 0.080                                     # half its thickness
ROUND, HOLE_ROUND = 0.050, 0.012                 # how far in from its edge, and from the lens, it is rounded
SEAT, LENS_DOME = 0.030, 0.014                   # the lens's face: how far before the middle, how much it bulges

# the right half of the frame, clockwise from the middle of its top: pixels from the middle, pixels down the sheet
OUTLINE = [(0, 260), (30, 258.6), (60, 257), (100, 255.6), (140, 255), (180, 256), (212, 259), (240, 265), (258, 275), (267, 286), (271.5, 300),
           (271.5, 318), (269.5, 335), (265, 358), (260, 382), (254, 410), (249, 432), (242, 453), (232.5, 471), (219, 486), (199, 497), (172, 504),
           (140, 506), (108, 505), (84, 501), (66, 494.5), (53, 485), (43, 473), (35.5, 459), (29, 443), (24, 426), (19, 411), (12, 399), (0, 393)]
OUT_MARKS = [(0, 260), (258, 275), (219, 486), (140, 506), (53, 485), (0, 393)]
# the lens, starting at its upper inner corner
GLASS = [(41.5, 302), (49, 294.5), (62, 291.5), (95, 291), (130, 291), (165, 291), (198, 291.5), (212, 294.5), (220.5, 302), (224, 315), (224, 340),
         (222, 370), (218.5, 400), (212, 430), (205, 447), (193, 462), (176, 472), (153, 477), (125, 477.8), (95, 476), (76, 471), (61.5, 461),
         (51.5, 447), (45, 430), (40.5, 402), (38, 370), (37.1, 355), (36.5, 340), (37.5, 316), (41.5, 302)]
GLASS_MARKS = [(41.5, 302), (220.5, 302), (193, 462), (125, 477.8), (61.5, 461), (37.1, 355), (41.5, 302)]
COLUMNS = [9, 8, 5, 5, 6, 5]                     # between the marks; the last ones cross the bridge
SHINE_FROM, SHINE_TO, NEXT_LENS = 456.0, 519.0, 272.0    # across + 2 * down, in pixels, on the left lens; the right one is this far on

# an arm: its middle, half its thickness, half its height, the way its outside faces
ARM = [((0.520, -0.575, 3.100), 0.036, 0.088, (1, -0.10)), ((0.534, -0.500, 3.100), 0.042, 0.094, (1, -0.15)),
       ((0.575, -0.410, 3.108), 0.045, 0.094, (1, -0.36)), ((0.640, -0.300, 3.130), 0.046, 0.090, (1, -0.42)),
       ((0.697, -0.190, 3.165), 0.046, 0.084, (1, -0.36)), ((0.740, -0.080, 3.213), 0.047, 0.076, (1, -0.24)),
       ((0.766, 0.030, 3.262), 0.048, 0.068, (1, -0.12)), ((0.779, 0.130, 3.298), 0.049, 0.061, (1, 0.00)),
       ((0.779, 0.215, 3.309), 0.048, 0.058, (1, 0.08)), ((0.769, 0.290, 3.293), 0.047, 0.058, (1, 0.18)),
       ((0.754, 0.350, 3.250), 0.045, 0.059, (1, 0.27)), ((0.740, 0.396, 3.185), 0.044, 0.059, (1, 0.30)),
       ((0.730, 0.427, 3.110), 0.043, 0.057, (1, 0.30)), ((0.725, 0.444, 3.035), 0.040, 0.052, (1, 0.30)),
       ((0.723, 0.451, 2.995), 0.032, 0.040, (1, 0.30)), ((0.722, 0.454, 2.974), 0.019, 0.023, (1, 0.30))]
ARM_END = (0.722, 0.455, 2.967)


def monkey(ds):
    from Fedora import monkey as wearer
    return wearer(ds)


def plastic(ds, name, color, dark, reach, rough, shine=False):
    """Plain plastic, darker where parts meet. Faces with no light at all are buried and stay bright, or they bleed out."""
    g = ds.Graph(name)
    if shine:
        right = g.math("GREATER_THAN", g.x, 0.0)
        across = g.math("SUBTRACT", g.math("DIVIDE", g.x, SX), g.math("MULTIPLY", right, NEXT_LENS))
        down = g.math("ADD", g.math("DIVIDE", g.math("SUBTRACT", TOP_Z, g.z), SZ), 255.0)
        u = g.math("ADD", across, g.math("MULTIPLY", down, 2.0))
        band = g.math("MULTIPLY", g.maprange(u, SHINE_FROM - 2, SHINE_FROM + 2), g.maprange(u, SHINE_TO + 2, SHINE_TO - 2))
        color = g.mix(color, SHINE, band)
    ao = g.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 32
    ao.inputs["Distance"].default_value = reach
    shade = g.ramp(ao.outputs["AO"], [(0.0, "#ffffff"), (0.05, "#ffffff"), (0.30, dark), (0.84, "#ffffff"), (1.0, "#ffffff")])
    return g.finish(g.mix(color, shade, 1.0, "MULTIPLY"), rough)


def studs(p):
    return (p[0] * SX, TOP_Z - (p[1] - 255.0) * SZ)


def rounded(points, marks, counts):
    """Points along a smooth curve through the given ones: so many between each two marks, closer together in the bends.
    Also the curve itself, and which way is to the right of it at each point: into the frame."""
    curve, at_mark, want = [], [], list(marks)
    for i in range(len(points) - 1):
        p0, p1, p2, p3 = points[max(i - 1, 0)], points[i], points[i + 1], points[min(i + 2, len(points) - 1)]
        if want and p1 == want[0]:
            at_mark.append(len(curve))
            want.pop(0)
        for k in range(12):
            t = k / 12
            curve.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
                               for a, b, c, d in zip(p0, p1, p2, p3)))
    curve.append(points[-1])
    at_mark.append(len(curve) - 1)
    curve = [studs(p) for p in curve]
    way = [math.atan2(b[1] - a[1], b[0] - a[0]) for a, b in zip(curve, curve[1:])]
    cost = [0.0]
    for i, (a, b) in enumerate(zip(curve, curve[1:])):
        turn = 0.0 if i == 0 else abs((way[i] - way[i - 1] + math.pi) % (2 * math.pi) - math.pi)
        cost.append(cost[-1] + math.dist(a, b) + 0.10 * turn)
    out, inward = [], []
    for (i0, i1), n in zip(zip(at_mark, at_mark[1:]), counts):
        for k in range(n):
            goal, i = cost[i0] + (cost[i1] - cost[i0]) * k / n, i0
            while cost[i + 1] < goal:
                i += 1
            t = (goal - cost[i]) / max(1e-9, cost[i + 1] - cost[i])
            out.append(tuple(a + (b - a) * t for a, b in zip(curve[i], curve[i + 1])))
            back, on = curve[max(i - 3, 0)], curve[min(i + 4, len(curve) - 1)]
            far = math.dist(back, on)
            inward.append(((on[1] - back[1]) / far, (back[0] - on[0]) / far))
    return out, curve, inward


def away(p, curve):
    """The distance from p to the curve."""
    best = 9.0
    for a, b in zip(curve, curve[1:]):
        ab = (b[0] - a[0], b[1] - a[1])
        t = min(1.0, max(0.0, ((p[0] - a[0]) * ab[0] + (p[1] - a[1]) * ab[1]) / max(1e-12, ab[0] ** 2 + ab[1] ** 2)))
        best = min(best, math.dist(p, (a[0] + ab[0] * t, a[1] + ab[1] * t)))
    return best


def build(out_dir):
    import bmesh
    import bpy
    from mathutils import Vector

    import dsart as ds

    FRAME, GLASS_FRONT, GLASS_BACK = range(3)
    edge, edge_line, inward = rounded(OUTLINE, OUT_MARKS, COLUMNS[:-1])
    hole, hole_line, _ = rounded(GLASS, GLASS_MARKS, COLUMNS)
    bridge = COLUMNS[-1]
    foot, top = studs(OUTLINE[-1])[1] + ROUND, studs(OUTLINE[0])[1] - ROUND
    edge += [(0.0, foot - ROUND)] + [(0.0, foot + (top - foot) * k / bridge) for k in range(1, bridge)]    # the arch's top, then up the middle
    inward[0] = (0.0, -1.0)
    inward += [(0.0, 1.0)] * bridge
    n, first = len(hole), len(hole) - bridge     # columns after `first` end on the mirror line, inside the bridge
    assert len(edge) == n

    def mid(x):
        return MID_Y + WRAP * (x / 0.593) ** 2

    def half(p):
        out, inn = min(1.0, away(p, edge_line) / ROUND), min(1.0, away(p, hole_line) / HOLE_ROUND)
        return HALF * math.sqrt(max(0.0, 1 - (1 - out) ** 2)) * (0.82 + 0.18 * math.sqrt(max(0.0, 1 - (1 - inn) ** 2)))

    def column(j):
        """From the lens to the edge: straight to where the rounding starts, then square to the edge. Or to the middle of the bridge."""
        a, b = hole[j], edge[j]
        wide = min(ROUND, 0.75 * math.dist(a, b))
        turn = b if j > first else tuple(q + i * wide for q, i in zip(b, inward[j]))
        near = min(HOLE_ROUND, 0.45 * math.dist(a, turn)) / math.dist(a, turn)
        spots = [a, tuple(p + (q - p) * near for p, q in zip(a, turn)), turn]
        if j <= first:
            spots += [tuple(q + i * wide * f for q, i in zip(b, inward[j])) for f in (0.54, 0.17, 0.0)]
        return spots

    bm = bmesh.new()

    def add(x, y, z):
        return bm.verts.new((x, y, z))

    front, back, glass = [], [], {-1: [], 1: []}
    cx, cz = sum(p[0] for p in hole) / n, sum(p[1] for p in hole) / n
    for j in range(n):
        spots = column(j)
        closed = j <= first
        heights = [half(p) for p in spots]
        if closed:
            heights[-1] = 0.0
        front.append([add(p[0], mid(p[0]) - h, p[1]) for p, h in zip(spots, heights)])
        back.append([add(p[0], mid(p[0]) + h, p[1]) for p, h in zip(spots, heights)] if not closed else
                    [add(p[0], mid(p[0]) + h, p[1]) for p, h in zip(spots[:-1], heights)] + [front[-1][-1]])
        for side in (-1, 1):
            glass[side].append([add(cx + (hole[j][0] - cx) * s, mid(cx + (hole[j][0] - cx) * s) + side * (SEAT + LENS_DOME * (1 - s * s)),
                                    cz + (hole[j][1] - cz) * s) for s in (1.0, 0.62)])
    for j in range(n):
        k = (j + 1) % n
        for sheet in (front, back):
            for r in range(min(len(sheet[j]), len(sheet[k])) - 1):
                a = [sheet[j][r], sheet[k][r], sheet[k][r + 1], sheet[j][r + 1]]
                bm.faces.new(a).material_index = FRAME
        for side, sheet, mat in ((-1, front, GLASS_FRONT), (1, back, GLASS_BACK)):
            g = glass[side]
            bm.faces.new((sheet[j][0], sheet[k][0], g[k][0], g[j][0])).material_index = FRAME
            bm.faces.new((g[j][0], g[k][0], g[k][1], g[j][1])).material_index = mat
    for side, mat in ((-1, GLASS_FRONT), (1, GLASS_BACK)):
        middle = add(cx, mid(cx) + side * (SEAT + LENS_DOME), cz)
        for j in range(n):
            bm.faces.new((glass[side][j][1], glass[side][(j + 1) % n][1], middle)).material_index = mat

    twin = {v: add(-v.co.x, v.co.y, v.co.z) for v in list(bm.verts)}
    for f in list(bm.faces):
        bm.faces.new([twin[v] for v in reversed(f.verts)]).material_index = f.material_index
    bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if abs(v.co.x) < 1e-6], dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    open_edges = sum(1 for e in bm.edges if len(e.link_faces) != 2)
    print(f"[make] frame: {len(bm.faces)} faces, {open_edges} edges that are not between two faces")
    me = bpy.data.meshes.new("Frame")
    bm.to_mesh(me)
    bm.free()
    frame = bpy.data.objects.new("Frame", me)
    bpy.context.scene.collection.objects.link(frame)

    # ---- arms: rounded slices along their middle line
    def power(x, p):
        return math.copysign(abs(x) ** p, x)

    def arm(side):
        spots, rings = [Vector(p) for p, *_ in ARM], []
        for i, (_, thick, tall, out) in enumerate(ARM):
            along = (spots[min(i + 1, len(spots) - 1)] - spots[max(i - 1, 0)]).normalized()
            out = Vector((*out, 0.0))
            out = (out - along * out.dot(along)).normalized()
            up = out.cross(along)
            ring = []
            for k in range(12):
                w = 2 * math.pi * k / 12
                p = spots[i] + out * power(math.cos(w), 0.75) * thick + up * power(math.sin(w), 0.80) * tall
                ring.append(Vector((p.x * side, p.y, p.z)))
            rings.append(ring)
        end = Vector((ARM_END[0] * side, *ARM_END[1:]))
        return ds.loft("Arm", rings, start="flat", end=end)

    arms = [arm(-1), arm(1)]
    black = plastic(ds, "Black", BLACK, "#8a8a8a", 0.10, 0.48)
    lens = plastic(ds, "Lens", LENS, "#7c7c80", 0.05, 0.28, shine=True)
    lens_back = plastic(ds, "LensBack", LENS, "#7c7c80", 0.05, 0.28)
    ds.set_materials(frame, [black, lens, lens_back])
    for o in arms:
        ds.set_materials(o, [black])
    glasses = ds.join([frame] + arms, "Sunglasses")
    ds.smooth(glasses, 50)

    names = [m.name for m in glasses.data.materials]

    def detail(face):
        name = names[face.material_index]
        return 1.3 if name == "Lens" else 0.45 if name == "LensBack" or face.normal.y > 0.8 else 1.0
    ds.unwrap_weighted(glasses, detail, size=TEX_SIZE)
    return glasses
