"""The player monkey, 4 studs tall to the top of its hair, from Vault/Reference Images/characters/monkey.png.

    py -3 Art/kit/make.py Monkey [--bake]

Every size below is in pixels of that sheet, turned into studs by X(), Y() and Z(). The torso, arms and legs are one
smooth skin of quads, so they bend well; each hand is a smaller one. The head, ears, hair, tail and feet are plain
shapes pushed into each other, which gives the crisp creases of the sheet. The face and belly are painted from the
front. The tail sits straight behind (creator, 2026-12-25). Rig: kit/rig15.py with RIG and rig_weights below.
"""
import math
import os

TEX_SIZE = 1024

S = 4.0 / 641                 # studs per pixel: feet at 653.5, top of the hair at 12.5
BODY_X, HEAD_X, MID_Y, FLOOR = 274.0, 278.5, 697.0, 653.5

FUR, FUR_DARK, SKIN, SKIN_DARK = "#b54e12", "#a8450c", "#ffbb6c", "#fbaf60"
NOSE, BROW, PUPIL, LIP, LIP_DARK, WHITE = "#b75727", "#4b2a17", "#3a2112", "#a3232a", "#6b1418", "#fbfbf8"


def X(px):
    """A distance to the monkey's left (+X), in pixels from its middle."""
    return px * S


def Y(px):
    """A column of the side view: small is the front (-Y)."""
    return (px - MID_Y) * S


def Z(px):
    """A row of any view: small is up."""
    return (FLOOR - px) * S


# joints for the rig, on the monkey's left (+X): (distance from the middle, side view column, row)
JOINTS = {"Waist": (0, 690, 440), "Neck": (0, 697, 300), "LeftShoulder": (61, 700, 314), "LeftElbow": (111, 701, 372),
          "LeftWrist": (161, 701, 430), "LeftHip": (54, 692, 478), "LeftKnee": (64, 692, 540),
          "LeftAnkle": (74, 692, 602), "TailBase": (0, 748, 453)}
POINTS = {name: (X(a), Y(b), Z(c)) for name, (a, b, c) in JOINTS.items()}

# the tail's centre line in the side view
TAIL = [(728, 440), (753, 455), (783, 469), (819, 474), (857, 463), (885, 435), (897, 396), (884, 357), (848, 337),
        (818, 347), (806, 373), (815, 394), (834, 400)]

# ---------------------------------------------------------------- skeleton, for kit/rig15.py


def tail_line():
    """The tail's centre line in studs (y, z), and how far along it every point is."""
    line = [(Y(a), Z(b)) for a, b in _curve(TAIL, closed=False)] + [(Y(TAIL[-1][0]), Z(TAIL[-1][1]))]
    far = [0.0]
    for a, b in zip(line, line[1:]):
        far.append(far[-1] + math.dist(a, b))
    return line, far


def tail_bones(count=5):
    """Evenly spaced along the tail, the first one where it leaves the body: (name, place, how far along)."""
    line, far = tail_line()
    base = min(range(len(line)), key=lambda i: math.dist(line[i], POINTS["TailBase"][1:]))
    out = []
    for k in range(count):
        at = far[base] + (far[-1] - far[base]) * k / count
        i = min(range(len(line)), key=lambda i: abs(far[i] - at))
        out.append((f"Tail{k + 1}", (0.0, *line[i]), far[i]))
    return out


def rig_weights(co, shell, tris):
    """Which bones move each vertex, by the piece it belongs to, and which parts that piece may be cut into."""
    import numpy as np

    bones = tail_bones()
    names = ["LowerTorso", "UpperTorso", "Head", "UpperArm", "LowerArm", "Hand", "UpperLeg", "LowerLeg", "Foot"]
    names += [b[0] for b in bones]
    ix = {n: i for i, n in enumerate(names)}
    W, own = np.zeros((len(co), len(names))), np.zeros((len(co), len(names)))
    P = np.c_[np.abs(co[:, 0]), co[:, 1:]]                 # the +X half
    ramp = lambda v, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
    shoulder, wrist = np.array(POINTS["LeftShoulder"]), np.array(POINTS["LeftWrist"])
    reach = float(np.linalg.norm(wrist - shoulder))
    arm = (wrist - shoulder) / reach
    along, above = (P - shoulder) @ arm, (P - shoulder) @ np.array([-arm[2], 0, arm[0]])
    found = {}

    for s in range(shell.max() + 1):
        v = np.where(shell == s)[0]
        p, lo, hi = P[v], P[v].min(0), P[v].max(0)

        def put(**weights):
            for n, w in weights.items():
                W[v, ix[n]] = w
                own[v, ix[n]] = 1

        if lo[2] > 2.1:
            kind = "head"
            put(Head=1)
        elif hi[2] < 0.45:
            kind = "foot"
            put(Foot=1)
        elif lo[0] > 0.7:
            kind = "hand"
            turn = ramp(along[v], reach - 0.02, reach + 0.13)          # the stub inside the cuff stays with the arm
            put(LowerArm=1 - turn, Hand=turn)
        elif hi[0] < 0.2:
            kind = "tail"
            line, far = tail_line()
            at = np.array(far)[np.linalg.norm(p[:, None, 1:] - np.array(line)[None], axis=2).argmin(1)]
            # the end inside the body does not turn with the tail; the last 1% keeps it in the tail's own mesh
            rest = 0.99 * (1 - ramp(at, bones[0][2] - 0.10, bones[0][2] + 0.10))
            W[v, ix["LowerTorso"]] = rest
            for k, (name, _, start) in enumerate(bones):
                on = ramp(at, start - 0.17, start + 0.17) if k else 1.0
                off = 1 - ramp(at, bones[k + 1][2] - 0.17, bones[k + 1][2] + 0.17) if k + 1 < len(bones) else 1.0
                put(**{name: (1 - rest) * on * off})
            own[v, ix["LowerTorso"]] = 0
        else:
            kind = "body"
            # the arm moves with its bones, the chest does not; in between, the weight spreads evenly over the skin
            sleeve = (along[v] > 0.40) & (above[v] > -0.21)
            chest = (p[:, 0] < 0.20) | (above[v] < -0.25)
            w = np.where(sleeve, 1.0, np.where(chest, 0.0, 0.5))
            here = np.full(len(co), -1)
            here[v] = np.arange(len(v))
            t = tris[shell[tris[:, 0]] == s]
            e = here[np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])]
            e = np.concatenate([e, e[:, ::-1]])
            count = np.bincount(e[:, 0], minlength=len(v))
            for _ in range(600):
                mean = np.bincount(e[:, 0], w[e[:, 1]], len(v)) / np.maximum(count, 1)
                w = np.where(sleeve | chest, w, mean)
            fore = ramp(along[v], reach / 2 - 0.12, reach / 2 + 0.12)
            up = ramp(p[:, 2], 1.20, 1.46)
            out = ramp(p[:, 0], 0.04, 0.32)                # the middle stays with the hips, or the belly gets pulled
            leg = 1 - ramp(p[:, 2], 0.84 + 0.08 * out, 1.04 + 0.23 * out)
            shin, ankle = 1 - ramp(p[:, 2], 0.59, 0.83), 1 - ramp(p[:, 2], 0.24, 0.40)
            still = 1 - w
            put(UpperArm=w * (1 - fore), LowerArm=w * fore, UpperTorso=still * up,
                LowerTorso=still * (1 - up) * (1 - leg), UpperLeg=still * leg * (1 - shin),
                LowerLeg=still * shin * (1 - ankle), Foot=still * ankle)
        found[kind] = found.get(kind, 0) + 1
    W[W < 0.004] = 0
    print("[rig15] pieces:", found)
    return names, W, own


# ---------------------------------------------------------------- paint (Pillow, before Blender starts)

# the sheet's front view, enlarged 4 times from column 150: outlines read off that picture, middle at 514
FACE = [(514, 482), (478, 463), (430, 430), (370, 402), (300, 389), (240, 397), (190, 425), (152, 480), (131, 550),
        (127, 630), (135, 700), (152, 760), (180, 830), (300, 930), (514, 960)]
BROW_LINE = [(218, 485), (226, 453), (252, 431), (295, 422), (342, 430), (386, 460), (425, 505), (446, 550),
             (440, 568), (420, 564), (394, 540), (350, 506), (310, 488), (270, 483), (235, 493)]
LIPS = [(342, 998), (400, 995), (500, 975), (600, 940), (668, 910), (700, 905), (714, 925), (710, 965), (690, 1010),
        (650, 1050), (600, 1075), (540, 1084), (470, 1075), (410, 1045), (365, 1015)]
TEETH = [(423, 1008), (480, 1003), (560, 984), (630, 954), (677, 928), (676, 965), (658, 1020), (620, 1044),
         (560, 1063), (500, 1067), (474, 1061), (448, 1032)]
MOUTH_CORNER = [(342, 998), (423, 1008), (448, 1032), (474, 1061), (460, 1070), (410, 1045), (365, 1015)]
FACE_BOX = (140, 0, 417, 310)             # columns and rows of the front view the face picture covers
BELLY_BOX = (204, 300, 344, 486)
PAINT = 8                                 # painted pixels per sheet pixel


def _curve(points, closed=True, steps=8):
    n, out = len(points), []
    for i in range(n if closed else n - 1):
        p = [points[(i + k) % n] if closed else points[min(max(i + k, 0), n - 1)] for k in (-1, 0, 1, 2)]
        for j in range(steps):
            t = j / steps
            out.append(tuple(0.5 * (2 * p[1][a] + (p[2][a] - p[0][a]) * t
                                    + (2 * p[0][a] - 5 * p[1][a] + 4 * p[2][a] - p[3][a]) * t * t
                                    + (3 * p[1][a] - p[0][a] - 3 * p[2][a] + p[3][a]) * t ** 3) for a in (0, 1)))
    return out


RIG = {
    "joints": {"LowerTorso": (0, Y(692), Z(460)), "UpperTorso": POINTS["Waist"], "Head": POINTS["Neck"],
               "UpperArm": POINTS["LeftShoulder"], "LowerArm": POINTS["LeftElbow"], "Hand": POINTS["LeftWrist"],
               "UpperLeg": POINTS["LeftHip"], "LowerLeg": POINTS["LeftKnee"], "Foot": POINTS["LeftAnkle"]},
    "arm_turn": 20, "hand_turn": -50,                      # arms 21 degrees out and thumbs forward: clear of the legs
    "smooth_first": True,
    "points": {"HatAttachment": ("Head", (0, Y(722), Z(46))),
               "GripAttachment": ("Hand", (X(188), Y(700), Z(463))),
               "ShoulderAttachment": ("UpperArm", (X(72), Y(700), Z(290))),
               "BodyBackAttachment": ("UpperTorso", (0, Y(750), Z(357)))},
    "root": {"size": [1.2, 1.4, 0.8], "centre": [0, 1.9, 0]},              # Roblox studs, HumanoidRootPart
    "extra": {"Tail": {"parent": "LowerTorso", "bones": [b[:2] for b in tail_bones()]}},
    "poses": {"walk": {"Tail1": (0, 0, 14), "Tail2": (0, 0, 10), "Tail3": (0, 0, 8), "Tail4": (0, 0, 6)},
              "grab": {"Tail1": (18, 0, 0), "Tail3": (15, 0, 0)},
              "stress": {"Tail1": (0, 0, 45), "Tail2": (0, 0, 30), "Tail3": (-30, 0, 0), "Tail4": (-30, 0, 0),
                         "Tail5": (-30, 0, 0)}},
}


def decals(out):
    from PIL import Image, ImageDraw

    def canvas(box, color):
        w, h = (box[2] - box[0]) * PAINT, (box[3] - box[1]) * PAINT
        rgb = tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))
        return Image.new("RGBA", (w, h), rgb + (0,))      # clear, but in the edge's own colour: no dark fringe

    face = canvas(FACE_BOX, SKIN)
    d = ImageDraw.Draw(face)

    def at(p):                                             # enlarged-picture point -> painted pixel
        return ((p[0] / 4 + 150 - FACE_BOX[0]) * PAINT, (p[1] / 4 - FACE_BOX[1]) * PAINT)

    def oval(cx, cy, rx, ry, color):
        (x, y), k = at((cx, cy)), PAINT / 4
        d.ellipse((x - rx * k, y - ry * k, x + rx * k, y + ry * k), fill=color)

    half = _curve(FACE, closed=False) + [FACE[-1]]
    d.polygon([at(p) for p in half + [(1028 - x, y) for x, y in half[::-1]]], fill=SKIN)
    for side in (-1, 1):
        oval(514 + side * 181, 687, 124, 153, "#e79a55")   # a thin shadow round the eye
        oval(514 + side * 181, 687, 119, 149, WHITE)
        oval(514 + side * 125, 707, 63, 100, PUPIL)
        oval(514 + side * 125 + 12, 652, 16, 22, "#ffffff")
        brow = _curve(BROW_LINE)
        d.polygon([at(p if side < 0 else (1028 - p[0], p[1])) for p in brow], fill=BROW)
    d.polygon([at(p) for p in _curve(LIPS)], fill=LIP)
    d.polygon([at(p) for p in MOUTH_CORNER], fill=LIP_DARK)
    d.polygon([at(p) for p in TEETH], fill=WHITE)
    face.save(os.path.join(out, "paint_face.png"))

    belly = canvas(BELLY_BOX, SKIN)
    egg = []
    for i in range(180):
        a = 2 * math.pi * i / 180
        egg.append(((274 + 57 * math.cos(a) - BELLY_BOX[0]) * PAINT,
                    (403 + (70 if math.sin(a) > 0 else 91) * math.sin(a) - BELLY_BOX[1]) * PAINT))
    ImageDraw.Draw(belly).polygon(egg, fill=SKIN)
    belly.save(os.path.join(out, "paint_belly.png"))


# ---------------------------------------------------------------- shapes

def build(out_dir):
    import bmesh
    import bpy
    import dsart as ds
    import numpy as np
    from mathutils import Vector
    from sdfmesh import Cone, Ellipsoid, Model

    # ---- helpers

    def ball(name, c, r, segs, rings, p=2.0, floor=None, mat=0):
        """An ellipsoid with its poles up and down; p above 2 makes it boxier seen from the front and side (one
        number, or one for the top half and one for the bottom half)."""
        rows, halves = [], p if isinstance(p, tuple) else (p, p)
        for i in range(1, rings):
            a = math.pi * i / rings
            p = halves[0] if a <= math.pi / 2 else halves[1]
            up = math.copysign(abs(math.cos(a)) ** (2 / p), math.cos(a))
            out = math.sin(a) ** (2 / p)
            rows.append(ds.ellipse_ring((c[0], c[1], c[2] + r[2] * up), (1, 0, 0), (0, 1, 0), r[0] * out, r[1] * out,
                                        segs))
        obj = ds.loft(name, rows, [mat] * (len(rows) - 1), start=(c[0], c[1], c[2] + r[2]),
                      end=(c[0], c[1], c[2] - r[2]))
        if floor is not None:                              # a flat sole at this height
            for v in obj.data.vertices:
                v.co.z = max(v.co.z, floor)
        return obj

    def tube(name, points, radii, side, segs, per=3, mat=0):
        """A round bar along a smooth curve, with round ends. side: a direction square to the first cross-section."""
        path = ds.spline(points, per)
        rad = [radii[min(int(i / per), len(radii) - 2)] * (1 - (i % per) / per)
               + radii[min(int(i / per), len(radii) - 2) + 1] * ((i % per) / per) for i in range(len(path) - 1)]
        rad.append(radii[-1])
        u, rows = Vector(side), []
        ends = {0: -1, len(path) - 1: 1}
        for i, (p, r) in enumerate(zip(path, rad)):
            t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            u = (u - t * u.dot(t)).normalized()
            v = t.cross(u)
            ring = ds.ellipse_ring(p, u, v, r, r, segs)
            caps = [ds.ellipse_ring(p + t * (ends.get(i, 0) * r * math.sin(a)), u, v, r * math.cos(a),
                                    r * math.cos(a), segs) for a in (math.radians(32), math.radians(64))]
            if i == 0:
                tip0 = p - t * r
                rows += caps[::-1] + [ring]
            elif i == len(path) - 1:
                tip1 = p + t * r
                rows += [ring] + caps
            else:
                rows.append(ring)
        return ds.loft(name, rows, [mat] * (len(rows) - 1), start=tip0, end=tip1)

    def quads(model, name, faces, mirror):
        """The model's surface as about this many even quads; mirror keeps the +X half and copies it across."""
        obj = model.mesh(name, voxel=0.03, remesh=0.02, extras=False)
        ds.activate(obj)
        done = bpy.ops.object.quadriflow_remesh(target_faces=faces, use_mesh_symmetry=False, use_preserve_sharp=False,
                                                use_preserve_boundary=False, smooth_normals=False, seed=0)
        assert "FINISHED" in done and len(obj.data.polygons) < faces * 2, f"{name}: no quads"
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        if mirror:
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=(0, 0, 0),
                                   plane_no=(1, 0, 0), clear_inner=True)
            bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.018)
        seam = {v for v in bm.verts if mirror and (v.is_boundary or v.co.x < 1e-3)}
        for turn in range(4):                              # even the quads out, staying on the true surface
            bm.normal_update()
            moved = {}
            for v in bm.verts:
                near = sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) - v.co
                moved[v] = v.co + (near - v.normal * near.dot(v.normal)) * (0.4 if turn < 3 else 0.0)
            on = model.project(np.array([moved[v][:] for v in bm.verts]), iters=4)
            for v, p in zip(bm.verts, on):
                v.co = Vector(p)
                if v in seam:
                    v.co.x = 0.0
        if mirror:
            bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
            copy = bmesh.ops.duplicate(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:])["geom"]
            for v in copy:
                if isinstance(v, bmesh.types.BMVert):
                    v.co.x = -v.co.x
            bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        for f in bm.faces:
            f.material_index = 0
        bm.to_mesh(obj.data)
        bm.free()
        return obj

    def mirrored(obj):
        """A copy on the monkey's right."""
        new = obj.copy()
        new.data = obj.data.copy()
        bpy.context.scene.collection.objects.link(new)
        bm = bmesh.new()
        bm.from_mesh(new.data)
        for v in bm.verts:
            v.co.x = -v.co.x
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        bm.to_mesh(new.data)
        bm.free()
        return new

    def drop_hidden(objs, depth=0.035):
        """Removes the faces buried deeper than depth inside another shape of the same rigid group."""
        from mathutils.bvhtree import BVHTree

        trees = [BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons])
                 for o in objs]

        def buried(p, tree):
            if tree.find_nearest(p)[3] < depth:
                return False
            votes = 0
            for way in (Vector((0.31, 0.22, 0.92)), Vector((-0.83, 0.41, 0.37)), Vector((0.12, -0.95, -0.28))):
                way, start, hits = way.normalized(), p.copy(), 0
                while (hit := tree.ray_cast(start, way)[0]) is not None:
                    hits, start = hits + 1, hit + way * 1e-4
                votes += hits % 2
            return votes >= 2

        for i, o in enumerate(objs):
            bm = bmesh.new()
            bm.from_mesh(o.data)
            gone = [f for f in bm.faces if any(
                all(buried(v.co, t) for v in f.verts) and buried(f.calc_center_median(), t)
                for j, t in enumerate(trees) if j != i)]
            bmesh.ops.delete(bm, geom=gone, context="FACES")
            bm.to_mesh(o.data)
            bm.free()

    class Skull:
        """The skull ball as a distance field, so the hair can be blended into it."""

        def __init__(self, c, r, p):
            self.c, self.r, self.p, self.bound = np.asarray(c, float), np.asarray(r, float), p, float(max(r)) * 1.2

        def size(self, P):
            q = np.abs((P - self.c) / self.r)
            return ((q[:, 0] ** 2 + q[:, 1] ** 2) ** (self.p / 2) + q[:, 2] ** self.p) ** (1 / self.p)

        def __call__(self, P):
            f = np.maximum(self.size(P), 1e-6)
            return np.linalg.norm(P - self.c, axis=1) * (1 - 1 / f)

    # ---- materials: slot numbers used by every shape
    BODY, HEAD, MUZZLE, PLAIN_FUR, PLAIN_SKIN, NOSE_MAT = range(6)

    def paint(name, base, base_dark, picture=None, box=None, middle=0.0, back=None):
        g = ds.Graph(name)
        color = g.ramp(g.noise(scale=1.3, detail=1.0), [(0.3, base_dark), (0.62, base)])
        rough = 0.85
        if picture:
            u = g.maprange(g.x, (box[0] - middle) * S, (box[2] - middle) * S, clamp=False)
            v = g.maprange(g.z, Z(box[3]), Z(box[1]), clamp=False)
            col, alpha = g.decal(os.path.join(out_dir, picture), u, v)
            alpha = g.math("MULTIPLY", alpha, g.math("LESS_THAN", g.y, back))
            color = g.mix(color, col, alpha)
        # soft shade in the creases. Skin buried inside another shape (no light at all) stays bright, or its dark
        # texels bleed out along the line where the two shapes meet
        ao = g.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 16
        ao.inputs["Distance"].default_value = 0.22
        shade = g.ramp(ao.outputs["AO"], [(0.0, "#ffffff"), (0.05, "#ffffff"), (0.16, "#bd9a86"), (1.0, "#ffffff")])
        g.finish(g.mix(color, shade, 1.0, "MULTIPLY"), rough)
        return g.mat

    materials = [
        paint("Body", FUR, FUR_DARK, "paint_belly.png", BELLY_BOX, BODY_X, Y(690)),
        paint("Head", FUR, FUR_DARK, "paint_face.png", FACE_BOX, HEAD_X, Y(712)),
        paint("Muzzle", SKIN, SKIN_DARK, "paint_face.png", FACE_BOX, HEAD_X, Y(650)),
        paint("Fur", FUR, FUR_DARK),
        paint("Skin", SKIN, SKIN_DARK),
        paint("Nose", NOSE, NOSE),
    ]

    # ---- torso, arms and legs: one skin
    arm_dir = Vector((X(100), 0, Z(430) - Z(312))).normalized()
    across = Vector((-arm_dir.z, 0, arm_dir.x))            # square to the arm, in the front view
    body = Model()
    body.add(Cone((0, Y(693), Z(330)), (0, Y(686), Z(418)), X(58), X(77), flat=0.94), k=0)
    for side in (1, -1):
        body.add(Cone((side * X(50), Y(692), Z(472)), (side * X(74), Y(696), Z(602)), X(35), X(41), flat=1.16), k=0.11)
        body.add(Cone((side * X(61), Y(700), Z(314)), (side * X(178), Y(701), Z(451)), X(25), X(29), flat=1.16,
                      side=(side * across.x, 0, across.z)), k=0.08)
    wrist = Vector((X(161), Y(701), Z(430)))
    torso = quads(body, "Torso", 1350, mirror=True)
    bm = bmesh.new()
    bm.from_mesh(torso.data)
    for side in (1, -1):
        at, way = Vector((side * wrist.x, wrist.y, wrist.z)), Vector((side * arm_dir.x, 0, arm_dir.z))
        near = [f for f in bm.faces if (f.calc_center_median() - at).length < X(75) and f.calc_center_median().x * side > X(105)]
        geom = near + list({e for f in near for e in f.edges}) + list({v for f in near for v in f.verts})
        cut = bmesh.ops.bisect_plane(bm, geom=geom, dist=X(1.5), plane_co=at, plane_no=way, clear_outer=True)
        hem = [e for e in cut["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        turned = bmesh.ops.extrude_edge_only(bm, edges=hem)["geom"]
        for v in turned:
            if isinstance(v, bmesh.types.BMVert):
                v.co += (at - v.co) * 0.2
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(torso.data)
    bm.free()

    # ---- hand: the fingers fan half sideways and half front to back, so three show from the front and from the side
    fan = (across * 0.72 + Vector((0, 0.69, 0))).normalized()
    hand = Model()
    hand.add(Cone((X(158), Y(701), Z(426)), (X(176), Y(701), Z(448)), X(25.5), X(27), flat=1.16, side=across), k=0)
    hand.add(Ellipsoid((X(183), Y(701), Z(456)), (X(44), X(30), X(36)), axis=arm_dir, side=fan), k=0.05)
    for base, tip, r0, r1 in (((197, 719, 460), (230, 733, 492), 16, 15), ((190, 702, 467), (214, 702, 510), 17, 16),
                              ((179, 685, 470), (192, 671, 510), 16, 15), ((164, 692, 458), (143, 687, 490), 16, 15)):
        hand.add(Cone(*((X(a), Y(b), Z(c)) for a, b, c in (base, tip)), X(r0), X(r1)), k=0.03)
    left_hand = quads(hand, "LeftHand", 480, mirror=False)
    bm = bmesh.new()                                       # cut just inside the cuff: a longer stub would poke through
    bm.from_mesh(left_hand.data)                           # the sleeve when the wrist bends
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=X(1.0),
                           plane_co=wrist - arm_dir * X(4), plane_no=arm_dir, clear_inner=True)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(left_hand.data)
    bm.free()

    # ---- foot: three long toes pushed into a heel. Each sole has its own height, or they flicker where they overlap
    foot = [ball("Heel", (X(87), Y(694), X(25)), (X(56), X(61), X(36)), 20, 9, p=2.3, floor=0.012)]
    for name, x, front, back, half, floor in (("ToeOut", 124, 608, 742, 25, 0.0), ("ToeMid", 88, 591, 735, 27, 0.008),
                                       ("ToeIn", 48, 580, 728, 27, 0.004)):
        foot.append(ball(name, (X(x), Y((front + back) / 2), X(25)), (X(half), X((back - front) / 2), X(29)), 14, 8,
                         p=2.3, floor=floor))
    drop_hidden(foot)
    left_foot = ds.join(foot, "LeftFoot")

    # ---- tail
    tail = tube("Tail", [(0, Y(a), Z(b)) for a, b in TAIL], [X(23)] + [X(20.5)] * 9 + [X(20), X(19.5), X(19)], (1, 0, 0),
                12, per=3)

    # ---- head
    fur = Model()                                          # skull and hair: one smooth surface
    fur.add(Skull((0, Y(722), Z(172)), (X(116), X(121), X(126)), 2.35), k=0)
    fur.add(Ellipsoid((0, Y(642), Z(250)), (X(94), X(58), X(41))), k=0.13)        # the eyes run down onto the muzzle
    # each lock: (from the middle, side view column, row, radius) from root to tip, then how softly each stretch joins
    for spots, soft in ((((-14, 688, 110, 51), (-14, 677, 78, 50), (-6, 688, 58, 45), (13, 706, 45, 32),
                          (31, 723, 39, 21), (43, 735, 35, 14), (50, 742, 32, 8.5)),
                         (0.10, 0.06, 0.05, 0.03, 0.02, 0.015)),
                        (((-34, 736, 92, 33), (-25, 734, 58, 23), (-16, 735, 38, 14), (-5, 738, 27, 7)),
                         (0.05, 0.03, 0.02)),
                        (((-58, 746, 96, 30), (-76, 765, 74, 24), (-84, 787, 73, 18), (-90, 803, 73, 12.5),
                          (-95, 816, 73, 7.5)), (0.05, 0.03, 0.02, 0.015))):
        for (x0, y0, z0, r0), (x1, y1, z1, r1), k in zip(spots, spots[1:], soft):
            fur.add(Cone((X(x0), Y(y0), Z(z0)), (X(x1), Y(y1), Z(z1)), X(r0), X(r1)), k=k)
    skull = fur.mesh("Skull", voxel=0.03, remesh=0.02, extras=False)
    thin = skull.modifiers.new("Thin", "DECIMATE")         # it never bends, so triangles go where it curves
    thin.ratio = 3400 / ds.tris(skull)
    ds.activate(skull)
    bpy.ops.object.modifier_apply(modifier=thin.name)
    on = fur.project(np.array([v.co[:] for v in skull.data.vertices]), iters=3)
    skull.data.vertices.foreach_set("co", on.astype(np.float32).ravel())
    skull.data.polygons.foreach_set("material_index", [HEAD] * len(skull.data.polygons))
    muzzle = ball("Muzzle", (0, Y(637), Z(248.5)), (X(108), X(66), X(46.5)), 32, 16, p=(2.7, 2.15), mat=MUZZLE)
    nose = ball("Nose", (0, Y(585), Z(210)), (X(17.5), X(19), X(12)), 12, 7, mat=NOSE_MAT)
    # ear: rings from the middle of its back, round the rim and down into the cup:
    # (size, height, lean towards the head, slot from here on)
    # the edge next to the head is buried in it, so the rim is open there and the tan runs into the head
    ear_out = Vector((0.72, -0.69, 0)).normalized()        # the way the cup faces
    ear_side = Vector((-ear_out.y, ear_out.x, 0))
    centre, rows, slots = Vector((X(144), Y(752), Z(184))), [], []
    for size, height, lean, slot in ((0.45, -17, 0, 0), (0.78, -14, 0, 0), (0.95, -7, 0, 0), (1.0, 1, 0, 0),
                                     (0.95, 9, 0, 0), (0.84, 12.5, -4, 0), (0.74, 10, -9, 0), (0.66, 4, -13, 1),
                                     (0.40, -1, -16, 1)):
        rows.append(ds.ellipse_ring(centre + ear_out * X(height) + ear_side * X(lean), ear_side, (0, 0, 1),
                                    X(67 * size), X(69 * size), 28))
        slots.append(PLAIN_SKIN if slot else PLAIN_FUR)
    ear = ds.loft("LeftEar", rows, slots[:-1], start=centre - ear_out * X(18),
                  end=centre - ear_out * X(2) - ear_side * X(17))
    ears = [ear, mirrored(ear)]
    drop_hidden([skull, muzzle, nose] + ears)

    # ---- one mesh
    for obj, slot in ((torso, BODY), (left_hand, PLAIN_SKIN), (left_foot, PLAIN_SKIN), (tail, PLAIN_FUR)):
        obj.data.polygons.foreach_set("material_index", [slot] * len(obj.data.polygons))
    parts = [torso, left_hand, mirrored(left_hand), left_foot, mirrored(left_foot), tail, skull, muzzle, nose] + ears
    for o in parts:
        ds.set_materials(o, materials)                     # before joining, which drops the slots of bare parts
        print(f"[make] {o.name}: {ds.tris(o)} triangles")
    monkey = ds.join(parts, "Monkey")
    monkey.data.shade_smooth()

    def detail(face):
        """Texture space by what players look at, a hair different per material: each colour then gets patches of its
        own, so the edge between two colours (the ears) follows the mesh instead of the pixels."""
        c, own = face.center, face.material_index * 1e-4
        if c.z > Z(300) and c.y < Y(700) and abs(c.x) < X(118):
            return 1.0 + own                               # the face
        if c.z > Z(300) and abs(c.x) > X(118):
            return 0.8 + own                               # the ears
        return (0.25 if c.z < Z(645) and face.normal.z < -0.8 else 0.6) + own

    ds.unwrap_weighted(monkey, detail, size=TEX_SIZE)
    return monkey
