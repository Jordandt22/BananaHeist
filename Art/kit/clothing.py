"""Shared steps for Roblox layered clothing built on Roblox's template body cage (build/MinerTShirt.py,
build/MinerPants.py).

A garment is three meshes:
- <Name>: the garment. Cut from the template's inner cage, smoothed, fitted off the body and given fabric thickness,
  so it is watertight. Roblox allows 4,000 triangles for one layered accessory.
- <Name>_InnerCage: the template's clothing cage, unchanged: it must match Roblox's standard cage vertex for vertex
  and UV for UV; that is how the garment is matched to whatever body wears it.
- <Name>_OuterCage: the same cage, with the vertices round the garment pushed out just past it, so clothing worn
  over it fits over it.
There is no rig: Roblox skins the garment to the wearer's body at runtime (WrapLayer.AutoSkin).

The template is Roblox's Combined_Templates.zip (Art/vendor/roblox-templates; extracted/Combined-Template.blend). It
is in studs, Z up, front -Y, and +X is the wearer's LEFT, like the rest of the kit.

Top level is stdlib only; everything else runs inside Blender. Build checks go into the report dict each garment
passes in (copied into stats.json).
"""
import math
import os

ART = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(ART, "vendor", "roblox-templates", "extracted", "Combined-Template.blend")
TEMPLATE_CAGES = ("YourClothingName_InnerCage", "YourClothingName_OuterCage")
MAX_TRIS = 4000            # Roblox's limit for one layered accessory


def vec(t):
    from mathutils import Vector
    return Vector(t)


def clamp01(x):
    return max(0.0, min(1.0, x))


def seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
    return (p - (a + ab * t)).length


# ---------------------------------------------------------------- template

def load_cages(name, report):
    """Appends the template's clothing cages with their world transforms applied, unparented, no materials, and
    names them <name>_InnerCage and <name>_OuterCage. The outer cage starts as an exact copy of the inner one (same
    vertex order and UVs); fit_outer_cage pushes it out later."""
    import bpy
    from mathutils import Matrix

    with bpy.data.libraries.load(TEMPLATE, link=False) as (src, dst):
        missing = [n for n in TEMPLATE_CAGES if n not in src.objects]
        if missing:
            raise RuntimeError(f"template has no {missing}")
        dst.objects = list(TEMPLATE_CAGES) + [n for n in src.objects if n == "Clothing Cages"]
    for o in dst.objects:
        bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    cages = []
    for o in dst.objects:
        if o.type != "MESH":
            continue
        mw = o.matrix_world.copy()
        o.parent = None
        o.data.transform(mw)
        if mw.determinant() < 0:
            o.data.flip_normals()
        o.matrix_world = Matrix.Identity(4)
        o.data.materials.clear()
        cages.append(o)
    for o in dst.objects:
        if o.type != "MESH":
            bpy.data.objects.remove(o, do_unlink=True)
    inner, outer = cages
    inner.data.update()
    # Cage normals must face out of the body: check a point on the chest
    chest = min((v for v in inner.data.vertices if abs(v.co.x) < 0.12 and 0.7 < v.co.z < 1.2), key=lambda v: v.co.y)
    if chest.normal.y > 0:
        inner.data.flip_normals()
        outer.data.flip_normals()
        inner.data.update()
    same = all((a.co - b.co).length < 1e-5 for a, b in zip(inner.data.vertices, outer.data.vertices))
    report["template_cages_identical"] = same

    inner.name = f"{name}_InnerCage"
    inner.data.name = inner.name
    old = outer.data
    outer.data = inner.data.copy()
    bpy.data.meshes.remove(old)
    outer.name = f"{name}_OuterCage"
    outer.data.name = outer.name
    return inner, outer


# ---------------------------------------------------------------- mesh steps

def farthest(obj, body_bvh):
    """How far the garment's farthest vertex is from the body, and where: catches spikes."""
    worst, where = 0.0, None
    for v in obj.data.vertices:
        d = body_bvh.find_nearest(v.co)[3]
        if d > worst:
            worst, where = d, tuple(round(c, 3) for c in v.co)
    return round(worst, 3), where


def apply_modifiers(obj):
    import bpy

    deps = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(obj.evaluated_get(deps))
    old = obj.data
    mats = list(old.materials)
    obj.modifiers.clear()
    obj.data = me
    me.name = obj.name
    if len(me.materials) != len(mats):
        indices = [p.material_index for p in me.polygons]
        me.materials.clear()
        for m in mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", indices)
    bpy.data.meshes.remove(old)


def boundary_loops(bm):
    edges = {e for e in bm.edges if len(e.link_faces) == 1}
    loops = []
    while edges:
        start = edges.pop()
        loop, todo = {start}, [start]
        while todo:
            e = todo.pop()
            for v in e.verts:
                for e2 in v.link_edges:
                    if e2 in edges:
                        edges.discard(e2)
                        loop.add(e2)
                        todo.append(e2)
        loops.append(loop)
    return loops


def keep_biggest(bm):
    """Deletes every connected piece but the biggest, and loose vertices."""
    import bmesh

    left = set(bm.faces)
    pieces = []
    while left:
        f0 = left.pop()
        piece, todo = {f0}, [f0]
        while todo:
            f = todo.pop()
            for e in f.edges:
                for g in e.link_faces:
                    if g in left:
                        left.discard(g)
                        piece.add(g)
                        todo.append(g)
        pieces.append(piece)
    pieces.sort(key=len, reverse=True)
    bmesh.ops.delete(bm, geom=[f for p in pieces[1:] for f in p], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")


def report_openings(bm, report):
    """The x, y and z range of each opening (boundary loop)."""
    report["openings"] = []
    for lp in boundary_loops(bm):
        vs = [v.co for e in lp for v in e.verts]
        report["openings"].append({k: (round(min(getattr(c, k) for c in vs), 3),
                                       round(max(getattr(c, k) for c in vs), 3)) for k in "xyz"})


def cut_mesh(inner_cage, cut):
    """A new object, no UVs, from the inner cage after cut(bm) has cut the garment's outline; quads where possible."""
    import bmesh
    import bpy

    bm = bmesh.new()
    bm.from_mesh(inner_cage.data)
    for layer in list(bm.loops.layers.uv):
        bm.loops.layers.uv.remove(layer)
    cut(bm)
    bmesh.ops.join_triangles(bm, faces=bm.faces, cmp_materials=True, angle_face_threshold=math.radians(40),
                             angle_shape_threshold=math.radians(40))
    faces = len(bm.faces)
    me = bpy.data.meshes.new("Cut")
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new("Cut", me)
    bpy.context.scene.collection.objects.link(obj)
    return obj, faces


def subdivide(obj, levels):
    sub = obj.modifiers.new("Smooth", "SUBSURF")
    sub.levels = sub.render_levels = levels
    sub.boundary_smooth = "PRESERVE_CORNERS"
    apply_modifiers(obj)


def fit_to_body(obj, body_bvh, step, min_gap, planes=(), rounds=4):
    """Moves every vertex by step(v, p, n, signed) (p and n: the nearest body point and its normal; signed: the
    vertex's height above it), 85% of the way, smoothing between rounds; then nothing may be closer than min_gap.
    Opening edges that lie on one of the planes ((point, normal) pairs) are put back on it, so hems stay straight."""
    import bmesh

    for r in range(rounds + 1):
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.normal_update()
        inner = [v for v in bm.verts if not v.is_boundary]
        for v in bm.verts:
            p, n, _, _ = body_bvh.find_nearest(v.co)
            signed = (v.co - p).dot(n)
            on = [(co, nrm) for co, nrm in planes if v.is_boundary and abs((v.co - vec(co)).dot(vec(nrm))) < 1e-4]
            if r < rounds:
                v.co += step(v, p, n, signed) * 0.85
            elif signed < min_gap:
                v.co += n * (min_gap - signed)
            for co, nrm in on:
                nrm = vec(nrm)
                v.co -= nrm * (v.co - vec(co)).dot(nrm)
        if r < rounds:
            bmesh.ops.smooth_vert(bm, verts=inner, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        bm.to_mesh(obj.data)
        bm.free()
    obj.data.update()


def count_open(obj):
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    n = sum(1 for v in bm.verts if v.is_boundary)
    bm.free()
    return n


def symmetric_decimate(obj, target, report):
    """Collapses the garment to target triangles, mirrored in x; the openings' edge loops are kept."""
    import bmesh

    tris = sum(len(p.vertices) - 2 for p in obj.data.polygons)
    if tris <= target:
        return
    group = obj.vertex_groups.new(name="keep")
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    edge_verts = {v.index for v in bm.verts if v.is_boundary}
    ring = {v2.index for v in bm.verts if v.is_boundary for e in v.link_edges for v2 in e.verts}
    mats = {v.index for v in bm.verts if len({f.material_index for f in v.link_faces}) > 1}
    bm.free()
    group.add(list(edge_verts | ring | mats), 1.0, "REPLACE")
    # Collapse decimation adds cost to edges whose vertices weigh less than 1: inverted, the openings weigh 0
    mod = obj.modifiers.new("Decimate", "DECIMATE")
    mod.decimate_type = "COLLAPSE"
    mod.ratio = target / tris
    mod.use_symmetry = True
    mod.symmetry_axis = "X"
    mod.vertex_group = "keep"
    mod.invert_vertex_group = True
    mod.vertex_group_factor = 50.0
    before = len(edge_verts)
    apply_modifiers(obj)
    obj.vertex_groups.clear()
    report["opening_verts"] = [before, count_open(obj)]    # before and after: the openings should keep theirs


def solidify(obj, thickness, material_offset):
    """Fabric thickness, inwards; the inside and the rims round the openings get material_offset slots on."""
    solid = obj.modifiers.new("Fabric", "SOLIDIFY")
    solid.thickness = thickness
    solid.offset = -1.0
    solid.use_rim = True
    solid.use_even_offset = False       # even thickness spikes out at tight corners (armpits, crotch)
    solid.thickness_clamp = 1.0         # never thicker than the edges around a vertex are long
    solid.material_offset = material_offset
    solid.material_offset_rim = material_offset
    apply_modifiers(obj)


def slab(bvh, rays, raise_, sink, front_mat, back_mat, name):
    """A thin piece laid on the garment (a patch, a pocket): rays is a grid (rows of (origin, direction)) cast at
    the garment; each hit gives a front vertex raise_ out along the surface normal and a back one sink inside it.
    Front faces get front_mat, the back and the rim back_mat. Each vertex gets "su" and "sv", 0 to 1 across the
    grid, for the paint."""
    import bmesh
    import bpy

    nv, nu = len(rays), len(rays[0])
    bm = bmesh.new()
    su = bm.verts.layers.float.new("su")
    sv = bm.verts.layers.float.new("sv")
    front, back = [], []
    for j, row in enumerate(rays):
        rf, rb = [], []
        for i, (origin, direction) in enumerate(row):
            loc, nrm, _, _ = bvh.ray_cast(vec(origin), vec(direction))
            if loc is None:
                raise RuntimeError(f"{name}: ray from {tuple(round(c, 3) for c in origin)} misses the garment")
            f, b = bm.verts.new(loc + nrm * raise_), bm.verts.new(loc - nrm * sink)
            for v in (f, b):
                v[su], v[sv] = i / (nu - 1), j / (nv - 1)
            rf.append(f)
            rb.append(b)
        front.append(rf)
        back.append(rb)
    for j in range(nv - 1):
        for i in range(nu - 1):
            bm.faces.new((front[j][i], front[j][i + 1], front[j + 1][i + 1], front[j + 1][i])).material_index = front_mat
            bm.faces.new((back[j][i], back[j + 1][i], back[j + 1][i + 1], back[j][i + 1])).material_index = back_mat
    rim = ([(0, i) for i in range(nu)] + [(j, nu - 1) for j in range(1, nv)]
           + [(nv - 1, i) for i in range(nu - 2, -1, -1)] + [(j, 0) for j in range(nv - 2, 0, -1)])
    for k in range(len(rim)):
        (j0, i0), (j1, i1) = rim[k], rim[(k + 1) % len(rim)]
        bm.faces.new((front[j0][i0], back[j0][i0], back[j1][i1], front[j1][i1])).material_index = back_mat
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def write_attributes(obj, measure, keys):
    """Per-vertex float attributes the paint reads: measure(co, normal) returns a dict with every key."""
    me = obj.data
    me.update()
    values = {k: [] for k in keys}
    for v in me.vertices:
        m = measure(v.co, v.normal)
        for k in keys:
            values[k].append(m[k])
    for k in keys:
        attr = me.attributes.get(k) or me.attributes.new(k, "FLOAT", "POINT")
        attr.data.foreach_set("value", values[k])


# ---------------------------------------------------------------- UVs

def uv_islands(bm, uv):
    index = {f: i for i, f in enumerate(bm.faces)}
    parent = list(range(len(index)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def uv_at(f, v):
        return next(lp[uv].uv for lp in f.loops if lp.vert == v)

    for e in bm.edges:
        if len(e.link_faces) != 2:
            continue
        f1, f2 = e.link_faces
        if all((uv_at(f1, v) - uv_at(f2, v)).length < 1e-5 for v in e.verts):
            parent[find(index[f1])] = find(index[f2])
    groups = {}
    for f, i in index.items():
        groups.setdefault(find(i), []).append(f)
    return list(groups.values())


def unwrap(ds, obj, weights, report):
    """Smart UV project; where the fabric folds over itself (armpits, crotch) islands overlap, so those faces are
    projected again at a tighter angle. Then each island is scaled by its main material's weight (texels per stud,
    relative to 1; by material name, because joining merges duplicate slots and indices shift) before packing."""
    import bmesh
    import bpy
    from mathutils import Vector

    bpy.context.scene.tool_settings.use_uv_select_sync = True
    ds.activate(obj)
    names = [s.material.name if s.material else "" for s in obj.material_slots]
    with ds._only(obj):
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(55), island_margin=0.004, area_weight=0.0,
                                 correct_aspect=True, scale_to_bounds=False)
        report["uv_overlaps"] = []
        for limit in (30, 15, 8, None):
            bpy.ops.mesh.select_all(action="SELECT")
            bpy.ops.uv.average_islands_scale()
            bpy.ops.uv.pack_islands(margin=0.004, rotate=True)
            bpy.ops.mesh.select_all(action="DESELECT")
            bpy.ops.uv.select_overlap()
            bm = bmesh.from_edit_mesh(obj.data)
            n = sum(1 for f in bm.faces if f.select)
            report["uv_overlaps"].append(n)
            if not n or limit is None:
                break
            bpy.ops.uv.smart_project(angle_limit=math.radians(limit), island_margin=0.004, area_weight=0.0,
                                     correct_aspect=True, scale_to_bounds=False)
        bm = bmesh.from_edit_mesh(obj.data)
        uv = bm.loops.layers.uv.active
        islands = uv_islands(bm, uv)
        for faces in islands:
            counts = {}
            for f in faces:
                counts[f.material_index] = counts.get(f.material_index, 0) + f.calc_area()
            k = weights.get(names[max(counts, key=counts.get)], 1.0)
            loops = [lp for f in faces for lp in f.loops]
            c = sum((lp[uv].uv for lp in loops), Vector((0.0, 0.0))) / len(loops)
            for lp in loops:
                lp[uv].uv = c + (lp[uv].uv - c) * k
        bmesh.update_edit_mesh(obj.data)
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.pack_islands(margin=0.004, rotate=True)
        bpy.ops.object.mode_set(mode="OBJECT")
    report["uv_islands"] = len(islands)
    obj["custom_uv"] = 1


# ---------------------------------------------------------------- outer cage

def fit_outer_cage(inner, outer, garment, margin, report):
    """Pushes the outer cage's vertices out along the body's normals until the garment is inside it with margin to
    spare. Each garment vertex belongs to the body face nearest it, and that face's corners go out as far as the
    garment stands off it; then any face a garment vertex still pokes through is nudged out. Vertices away from the
    garment stay on the inner cage."""
    from mathutils.bvhtree import BVHTree

    base = [v.co.copy() for v in inner.data.vertices]
    normals = [v.normal.copy() for v in inner.data.vertices]
    polys = [tuple(p.vertices) for p in inner.data.polygons]
    neighbours = [set() for _ in base]
    for p in polys:
        for a in p:
            neighbours[a].update(j for j in p if j != a)
    pts = [v.co.copy() for v in garment.data.vertices]
    inner_bvh = BVHTree.FromPolygons(base, polys)
    probes = []
    off = [0.0] * len(base)
    for s in pts:
        p, n_in, fi, _ = inner_bvh.find_nearest(s)
        t = (s - p).dot(n_in)
        probes.append((p, n_in, t, s))
        for vi in polys[fi]:
            off[vi] = max(off[vi], t + margin)
    for _ in range(2):              # no dents between pushed vertices
        off = [max(o, 0.6 * sum(off[j] for j in neighbours[i]) / max(1, len(neighbours[i])))
               for i, o in enumerate(off)]
    # Check: from the body under each garment vertex, straight out along the body's normal, the outer cage has to
    # be farther than the garment. In a crease the ray can meet another body part's cage first, facing back at it:
    # those faces are skipped. Where the cage is short, that face's corners go out (at most 0.3 in all).
    rounds, worst, where, short_count = 0, 0.0, None, 0
    for rounds in range(1, 9):
        cage = [b + n * o for b, n, o in zip(base, normals, off)]
        bvh = BVHTree.FromPolygons(cage, polys)
        need, worst, where, short_count = {}, 0.0, None, 0
        for p, n_in, t, s in probes:
            start, hit = p + n_in * 1e-4, None
            for _ in range(4):
                loc, fn, fi, _ = bvh.ray_cast(start, n_in, 1.0)
                if loc is None:
                    break
                if fn.dot(n_in) > 0.3:
                    hit = (loc, fi)
                    break
                start = loc + n_in * 1e-4
            if hit is None:
                continue
            short = t + margin - (hit[0] - p).dot(n_in)
            if short > 0.002:
                short_count += 1
                if short > worst:
                    worst, where = short, tuple(round(c, 3) for c in s)
                for vi in polys[hit[1]]:
                    need[vi] = max(need.get(vi, 0.0), short)
        if not need:
            break
        for vi, d in need.items():
            off[vi] = min(0.3, off[vi] + d)
    for v, b, n, o in zip(outer.data.vertices, base, normals, off):
        v.co = b + n * o
    outer.data.update()
    moved = [o for o in off if o > 1e-6]
    report["outer_cage"] = {"rounds": rounds, "short_points": short_count, "worst_short": round(worst, 4),
                            "worst_at": where, "verts_moved": len(moved),
                            "max_push": round(max(moved), 4) if moved else 0}


def finish(garment, inner, outer, report, out_dir):
    """Checks the triangle limit, marks the cages for export (blender_entry exports objects with "cage" but never
    bakes or renders them) and saves the built scene as out/<Name>/<Name>_built.blend, to look at from any angle."""
    import bpy

    import dsart as ds

    report["tris"] = ds.tris(garment)
    print(f"[{garment.name}] {report}")
    if report["tris"] > MAX_TRIS:
        raise RuntimeError(f"{report['tris']} triangles: over Roblox's {MAX_TRIS} for layered clothing")
    # The template's colour layer: joined pieces get alpha 0 in it, and a ViewportFrame then draws them see-through.
    for layer in list(garment.data.color_attributes):
        garment.data.color_attributes.remove(layer)
    for cage in (inner, outer):
        cage["cage"] = 1
        cage.data.shade_smooth()
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out_dir, f"{garment.name}_built.blend"), copy=True)


# ---------------------------------------------------------------- paint helpers (dsart.Graph)

def attr(g, name):
    n = g.nodes.new("ShaderNodeAttribute")
    n.attribute_type = "GEOMETRY"
    n.attribute_name = name
    return n.outputs["Fac"]


def band(g, value, lo, hi, soft=0.003):
    """1 where lo <= value <= hi."""
    return g.math("MULTIPLY", g.maprange(value, lo - soft, lo), g.maprange(value, hi + soft, hi))


def line(g, value, at, width):
    return g.maprange(g.math("ABSOLUTE", g.math("SUBTRACT", value, at)), width, width * 0.35)


def dashes(g, along, period=0.03):
    return g.maprange(g.math("SINE", g.math("MULTIPLY", along, 2 * math.pi / period)), -0.1, 0.35)
