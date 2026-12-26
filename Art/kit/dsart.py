"""BananaHeist art kit: building blocks for code-built models in Blender 5.x, run headless by kit/make.py.

Units are studs (1 Blender unit = 1 stud). Z is up and a model's front faces -Y.
A model is lofted from rings (handles, blades, beams), painted with procedural materials, then baked onto its
own UVs as the three maps a Roblox SurfaceAppearance uses: Color, Normal and Roughness.
"""
import math
import os

import bmesh
import bpy
from mathutils import Vector

ART = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ART, "out")


# ---------------------------------------------------------------- colour

def lin(hex_code, alpha=1.0):
    """'#RRGGBB' (sRGB, as picked from a reference) -> linear RGBA for shader nodes."""
    h = hex_code.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (out[0], out[1], out[2], alpha)


# ---------------------------------------------------------------- scene

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "NONE"
    scene.render.engine = "CYCLES"
    _use_gpu(scene)
    return scene


def _use_gpu(scene):
    if os.environ.get("DSART_CPU"):        # opt-in: render and bake on the CPU (when the GPU driver is failing)
        scene.cycles.device = "CPU"
        print("[dsart] Cycles on CPU (DSART_CPU set)")
        return
    try:
        cycles = bpy.context.preferences.addons["cycles"].preferences
    except KeyError:
        return
    for device_type in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
        try:
            cycles.compute_device_type = device_type
        except TypeError:
            continue
        cycles.get_devices()
        if any(d.type == device_type for d in cycles.devices):
            for d in cycles.devices:
                d.use = d.type == device_type
            scene.cycles.device = "GPU"
            print(f"[dsart] Cycles on GPU ({device_type})")
            return
    scene.cycles.device = "CPU"
    print("[dsart] Cycles on CPU")


def activate(obj):
    for o in bpy.context.view_layer.objects.selected:
        if o is not None:                    # an object removed since (fit() stand-ins appended from a file)
            o.select_set(False)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)


def _only(obj):
    return bpy.context.temp_override(active_object=obj, object=obj, selected_objects=[obj],
                                     selected_editable_objects=[obj])


# ---------------------------------------------------------------- geometry

def rect_ring(center, u, v, w, h, chamfer):
    """Eight points of a w x h rectangle with chamfered corners, in the plane spanned by unit vectors u and v."""
    hw, hh = w / 2, h / 2
    c = max(0.0, min(chamfer, hw * 0.8, hh * 0.8))
    pts = [(hw, -hh + c), (hw, hh - c), (hw - c, hh), (-hw + c, hh),
           (-hw, hh - c), (-hw, -hh + c), (-hw + c, -hh), (hw - c, -hh)]
    center, u, v = Vector(center), Vector(u), Vector(v)
    return [center + u * a + v * b for a, b in pts]


def ellipse_ring(center, u, v, rx, ry, segs=16):
    center, u, v = Vector(center), Vector(u), Vector(v)
    return [center + u * (rx * math.cos(2 * math.pi * i / segs)) + v * (ry * math.sin(2 * math.pi * i / segs))
            for i in range(segs)]


def loft(name, rings, mats=None, start="flat", end="flat"):
    """Bridges rings (lists of points, all the same length) into one closed mesh.

    mats: a material index per segment (len(rings) - 1). start / end: "flat" caps the open end, a point (x, y, z)
    closes it as a cone to that point, None leaves it open.
    """
    bm = bmesh.new()
    rows = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(rows[0])
    mats = list(mats) if mats else [0] * (len(rows) - 1)
    for i in range(len(rows) - 1):
        a, b = rows[i], rows[i + 1]
        for j in range(n):
            bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j])).material_index = mats[i]
    for ring, cap, index in ((rows[0], start, mats[0]), (rows[-1], end, mats[-1])):
        if cap is None:
            continue
        if cap == "flat":
            bm.faces.new(ring).material_index = index
        else:
            tip = bm.verts.new(cap)
            for j in range(n):
                bm.faces.new((ring[j], ring[(j + 1) % n], tip)).material_index = index
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def path_rings(samples, depth_of, chamfer_of):
    """Rings along a curved bar seen side-on (a pick, a blade): samples are (x, top, bottom) in studs, with z up.

    Each ring is a chamfered rectangle square to the bar's centre line: depth_of(x, thickness) deep in Y, with a
    chamfer_of(depth, thickness) chamfer. Thickness is measured square to the centre line.
    """
    centers = [Vector((x, 0.0, (top + bottom) / 2)) for x, top, bottom in samples]
    rings = []
    for i, (x, top, bottom) in enumerate(samples):
        prev_c = centers[max(i - 1, 0)]
        next_c = centers[min(i + 1, len(centers) - 1)]
        t = (next_c - prev_c).normalized()
        v = Vector((-t.z, 0.0, t.x))          # square to the centre line, in the XZ plane
        h = abs(top - bottom) * abs(t.x)     # outline heights are measured vertically
        d = depth_of(x, h)
        rings.append(rect_ring(centers[i], (0, 1, 0), v, d, h, chamfer_of(d, h)))
    return rings


def shear_x(ring, z_mid, height, amount):
    """Slants a ring: points above z_mid move -amount/2 in x, points below move +amount/2 (a raked end face)."""
    return [p + Vector(((z_mid - p.z) / height * amount, 0, 0)) for p in ring]


def join(objs, name):
    keep = objs[0]
    with bpy.context.temp_override(active_object=keep, object=keep, selected_objects=objs,
                                   selected_editable_objects=objs):
        bpy.ops.object.join()
    keep.name = name
    keep.data.name = name
    return keep


def set_materials(obj, materials):
    """Gives obj these material slots, keeping each face's slot index (clearing slots would reset them)."""
    indices = [p.material_index for p in obj.data.polygons]
    obj.data.materials.clear()
    for m in materials:
        obj.data.materials.append(m)
    obj.data.polygons.foreach_set("material_index", indices)
    obj.data.update()


def smooth(obj, angle=40):
    obj.data.shade_smooth()
    obj.data.set_sharp_from_angle(angle=math.radians(angle))


def as_list(objs):
    """A build may make one object or several (a helmet and its lamp): the kit takes either."""
    return list(objs) if isinstance(objs, (list, tuple)) else [objs]


def tris(objs):
    return sum(len(p.vertices) - 2 for o in as_list(objs) for p in o.data.polygons)


def bounds(objs):
    vs = [o.matrix_world @ v.co for o in as_list(objs) for v in o.data.vertices]
    lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    return lo, hi


def frame(axis):
    """Unit axis plus two unit vectors square to it and to each other."""
    axis = Vector(axis).normalized()
    helper = Vector((0, 0, 1)) if abs(axis.z) < 0.9 else Vector((1, 0, 0))
    u = axis.cross(helper).normalized()
    return axis, u, axis.cross(u).normalized()


def spline(points, per_segment=4):
    """Catmull-Rom curve through every point (for cables and straps)."""
    pts = [Vector(p) for p in points]
    out = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        for k in range(per_segment):
            t = k / per_segment
            out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (3 * p1 - p0 - 3 * p2 + p3) * t * t * t))
    out.append(pts[-1])
    return out


def circle_profile(r, segs=8):
    return [(r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs)) for i in range(segs)]


def rect_profile(a0, a1, b0, b1):
    """A rectangle in a sweep's cross-section: a along the sweep's normal, b across it."""
    return [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]


def sweep(name, path, normals, profile, mats=None, start="flat", end="flat"):
    """Sweeps a cross-section along a path (cables, straps, bands).

    normals: one vector per path point, or a function of the point; it is made square to the path and sets which
    way the profile's a axis points (b is tangent x normal). profile: [(a, b), ...], or a function of the point's
    index that returns one (to taper the ends).
    """
    path = [Vector(p) for p in path]
    n = len(path)
    rings = []
    for i, p in enumerate(path):
        t = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        nrm = Vector(normals(p) if callable(normals) else normals[i])
        nrm = (nrm - t * nrm.dot(t)).normalized()
        b = t.cross(nrm)
        prof = profile(i) if callable(profile) else profile
        rings.append([p + nrm * a + b * c for a, c in prof])
    return loft(name, rings, mats, start, end)


def prism(name, base, axis, radius, height, segs=6, chamfer=0.0, mat=0, turn=0.0):
    """A bolt head or a short cylinder standing on base, along axis; turn spins the polygon (radians)."""
    ax, u, v = frame(axis)
    u, v = u * math.cos(turn) + v * math.sin(turn), v * math.cos(turn) - u * math.sin(turn)
    base = Vector(base)
    rings = [ellipse_ring(base, u, v, radius, radius, segs)]
    if chamfer > 0:
        rings.append(ellipse_ring(base + ax * (height - chamfer), u, v, radius, radius, segs))
        rings.append(ellipse_ring(base + ax * height, u, v, radius - chamfer, radius - chamfer, segs))
    else:
        rings.append(ellipse_ring(base + ax * height, u, v, radius, radius, segs))
    return loft(name, rings, [mat] * (len(rings) - 1))


def block(name, center, size, chamfer=0.01, axes=((1, 0, 0), (0, 1, 0), (0, 0, 1)), mat=0):
    """A box with chamfered edges: size (sx, sy, sz) along the three axes."""
    ux, uy, uz = (Vector(a).normalized() for a in axes)
    c, (sx, sy, sz) = Vector(center), size
    ch = max(0.002, min(chamfer, sx * 0.4, sy * 0.4, sz * 0.4))
    rings = [rect_ring(c + uy * off, ux, uz, sx - 2 * inset, sz - 2 * inset, ch * (0.5 if inset else 1.0))
             for off, inset in ((-sy / 2, ch), (-sy / 2 + ch, 0.0), (sy / 2 - ch, 0.0), (sy / 2, ch))]
    return loft(name, rings, [mat] * 3)


def mark_piece(obj, value):
    """Tags every face of obj with a piece number; split_piece() later makes each piece its own object, after the
    whole lot is baked onto one set of maps."""
    attr = obj.data.attributes.get("piece") or obj.data.attributes.new("piece", "INT", "FACE")
    attr.data.foreach_set("value", [value] * len(obj.data.polygons))


def split_piece(obj, value, name):
    before = set(bpy.context.scene.objects)
    activate(obj)
    with _only(obj):
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_mode(type="FACE")
        bpy.ops.mesh.select_all(action="DESELECT")
        bm = bmesh.from_edit_mesh(obj.data)
        layer = bm.faces.layers.int.get("piece")
        for f in bm.faces:
            if f[layer] == value:
                f.select_set(True)
        bmesh.update_edit_mesh(obj.data)
        bpy.ops.mesh.separate(type="SELECTED")
        bpy.ops.object.mode_set(mode="OBJECT")
    new = next(o for o in bpy.context.scene.objects if o not in before)
    new.name = name
    new.data.name = name
    return new


# ---------------------------------------------------------------- procedural materials

class Graph:
    """Builds one procedural material. Coordinates are object space, in studs, so patterns keep their size."""

    def __init__(self, name):
        self.mat = bpy.data.materials.new(name)
        if self.mat.node_tree is None:
            self.mat.use_nodes = True
        self.nodes, self.links = self.mat.node_tree.nodes, self.mat.node_tree.links
        self.nodes.clear()
        self.out = self.nodes.new("ShaderNodeOutputMaterial")
        self.bsdf = self.nodes.new("ShaderNodeBsdfPrincipled")
        self.links.new(self.bsdf.outputs["BSDF"], self.out.inputs["Surface"])
        self.obj = self.nodes.new("ShaderNodeTexCoord").outputs["Object"]
        self.geo = self.nodes.new("ShaderNodeNewGeometry")
        self.normal = self.geo.outputs["Normal"]
        self.x, self.y, self.z = self._split(self.obj)
        self.nx, self.ny, self.nz = self._split(self.normal)

    # plumbing
    def _split(self, vec):
        sep = self.nodes.new("ShaderNodeSeparateXYZ")
        self.links.new(vec, sep.inputs[0])
        return sep.outputs[0], sep.outputs[1], sep.outputs[2]

    def _set(self, socket, value):
        if isinstance(value, bpy.types.NodeSocket):
            self.links.new(value, socket)
        elif isinstance(value, str):
            socket.default_value = lin(value)
        else:
            socket.default_value = value

    @staticmethod
    def _ident(node, ident, outputs=False):
        return next(s for s in (node.outputs if outputs else node.inputs) if s.identifier == ident)

    # values
    def math(self, op, a, b=0.0):
        n = self.nodes.new("ShaderNodeMath")
        n.operation = op
        self._set(n.inputs[0], a)
        self._set(n.inputs[1], b)
        return n.outputs[0]

    def maprange(self, value, a, b, c=0.0, d=1.0, clamp=True):
        n = self.nodes.new("ShaderNodeMapRange")
        n.clamp = clamp
        self._set(n.inputs["Value"], value)
        n.inputs["From Min"].default_value, n.inputs["From Max"].default_value = a, b
        n.inputs["To Min"].default_value, n.inputs["To Max"].default_value = c, d
        return n.outputs["Result"]

    def mixf(self, a, b, fac):
        n = self.nodes.new("ShaderNodeMix")
        n.data_type = "FLOAT"
        self._set(self._ident(n, "Factor_Float"), fac)
        self._set(self._ident(n, "A_Float"), a)
        self._set(self._ident(n, "B_Float"), b)
        return self._ident(n, "Result_Float", outputs=True)

    # vectors
    def scaled(self, vec, s):
        n = self.nodes.new("ShaderNodeVectorMath")
        n.operation = "MULTIPLY"
        self._set(n.inputs[0], vec)
        n.inputs[1].default_value = s
        return n.outputs["Vector"]

    def combine(self, x, y, z=0.0):
        n = self.nodes.new("ShaderNodeCombineXYZ")
        for i, v in enumerate((x, y, z)):
            self._set(n.inputs[i], v)
        return n.outputs[0]

    # textures
    def noise(self, vec=None, scale=1.0, detail=2.0, rough=0.5, distortion=0.0):
        n = self.nodes.new("ShaderNodeTexNoise")
        self._set(n.inputs["Vector"], vec if vec is not None else self.obj)
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = rough
        n.inputs["Distortion"].default_value = distortion
        return n.outputs["Fac"]

    def decal(self, path, u, v):
        """A painted image placed by (u, v) in 0..1; transparent outside. Returns (colour, alpha)."""
        n = self.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(path, check_existing=True)
        n.extension = "CLIP"
        self.links.new(self.combine(u, v), n.inputs["Vector"])
        return n.outputs["Color"], n.outputs["Alpha"]

    # colour
    def ramp(self, fac, stops):
        n = self.nodes.new("ShaderNodeValToRGB")
        elems = n.color_ramp.elements
        while len(elems) > 2:
            elems.remove(elems[-1])
        for i, (pos, col) in enumerate(stops):
            e = elems[i] if i < 2 else elems.new(pos)
            e.position = pos
            e.color = lin(col) if isinstance(col, str) else col
        if len(stops) == 1:
            elems.remove(elems[1])
        self._set(n.inputs["Fac"], fac)
        return n.outputs["Color"]

    def mix(self, a, b, fac, blend="MIX"):
        n = self.nodes.new("ShaderNodeMix")
        n.data_type = "RGBA"
        n.blend_type = blend
        self._set(self._ident(n, "Factor_Float"), fac)
        self._set(self._ident(n, "A_Color"), a)
        self._set(self._ident(n, "B_Color"), b)
        return self._ident(n, "Result_Color", outputs=True)

    # surface
    def bevel(self, radius):
        """Normal with rounded edges (bakes into the normal map, so low-poly edges catch the light)."""
        n = self.nodes.new("ShaderNodeBevel")
        n.samples = 8
        n.inputs["Radius"].default_value = radius
        return n.outputs["Normal"]

    def edge(self, radius, lo=0.99, hi=0.93):
        """0..1 mask on convex and concave edges: where a rounded normal leaves the true one."""
        dot = self.nodes.new("ShaderNodeVectorMath")
        dot.operation = "DOT_PRODUCT"
        self.links.new(self.bevel(radius), dot.inputs[0])
        self.links.new(self.normal, dot.inputs[1])
        return self.maprange(dot.outputs["Value"], lo, hi)

    def occlude(self, color, distance, dark):
        """Paints ambient occlusion into the colour: crevices and contact shadows."""
        n = self.nodes.new("ShaderNodeAmbientOcclusion")
        n.samples = 16
        n.inputs["Distance"].default_value = distance
        shade = self.ramp(n.outputs["AO"], [(0.0, dark), (1.0, "#ffffff")])
        return self.mix(color, shade, 1.0, "MULTIPLY")

    def bump(self, height, strength, distance, normal=None, invert=False):
        n = self.nodes.new("ShaderNodeBump")
        n.invert = invert
        n.inputs["Strength"].default_value = strength
        n.inputs["Distance"].default_value = distance
        self._set(n.inputs["Height"], height)
        if normal is not None:
            self.links.new(normal, n.inputs["Normal"])
        return n.outputs["Normal"]

    def finish(self, color, rough, normal=None):
        self._set(self.bsdf.inputs["Base Color"], color)
        self._set(self.bsdf.inputs["Roughness"], rough)
        self.bsdf.inputs["Metallic"].default_value = 0.0
        if normal is not None:
            self.links.new(normal, self.bsdf.inputs["Normal"])
        return self.mat


# ---------------------------------------------------------------- bake

def unwrap(obj, margin=0.006):
    activate(obj)
    with _only(obj):
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=margin, area_weight=0.0,
                                 correct_aspect=True, scale_to_bounds=False)
        bpy.ops.uv.pack_islands(margin=margin, rotate=True)
        bpy.ops.object.mode_set(mode="OBJECT")


def unwrap_weighted(obj, weight_of, margin=0.004, size=1024):
    """UVs with texture space by what shows: faces are smart-projected in groups of equal weight (so no island mixes
    them), every island is scaled by its faces' weight, then all are packed. weight_of(polygon) -> a scale on the
    island's size: 1 for what players see, about 0.12 for faces against a wall or the floor. Marks the object
    "custom_uv" so bake() keeps these UVs, and prints the texels per stud for each weight."""
    me = obj.data
    weights = [weight_of(p) for p in me.polygons]
    activate(obj)
    bpy.context.scene.tool_settings.use_uv_select_sync = True
    for want in sorted(set(weights)):
        bpy.ops.object.mode_set(mode="EDIT")
        em = bmesh.from_edit_mesh(me)
        em.faces.ensure_lookup_table()
        for f in em.faces:
            f.select_set(weights[f.index] == want)
        bmesh.update_edit_mesh(me)
        bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=margin, area_weight=0.0,
                                 correct_aspect=True, scale_to_bounds=False)
        bpy.ops.object.mode_set(mode="OBJECT")
    bm = bmesh.new()
    bm.from_mesh(me)
    uv = bm.loops.layers.uv.active
    bm.faces.ensure_lookup_table()
    parent = list(range(len(bm.faces)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    # islands as pack_islands sees them: faces that share a vertex at the same UV are one island, even if they share
    # no edge (joined by edges only, two islands touching at a corner were scaled apart and then packed as one,
    # overlapping)
    for v in bm.verts:
        loops = list(v.link_loops)
        for i, a in enumerate(loops):
            for b in loops[i + 1:]:
                if (a[uv].uv - b[uv].uv).length < 1e-5:
                    parent[find(a.face.index)] = find(b.face.index)
    islands = {}
    for f in bm.faces:
        islands.setdefault(find(f.index), []).append(f)
    # each group was projected on its own, at its own scale: bring every island to the same texels per stud first,
    # then scale it by its weight
    for faces in islands.values():
        k = sorted(weights[f.index] for f in faces)[len(faces) // 2]
        area = sum(f.calc_area() for f in faces)
        uv_area = 0.0
        for f in faces:
            pts = [lp[uv].uv for lp in f.loops]
            uv_area += abs(sum(a.x * b.y - b.x * a.y for a, b in zip(pts, pts[1:] + pts[:1]))) / 2
        if area < 1e-9 or uv_area < 1e-12:
            continue
        s = math.sqrt(area / uv_area) * k
        loops = [lp for f in faces for lp in f.loops]
        c = sum((lp[uv].uv for lp in loops), Vector((0.0, 0.0))) / len(loops)
        for lp in loops:
            lp[uv].uv = c + (lp[uv].uv - c) * s
    bm.to_mesh(me)
    bm.free()
    activate(obj)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(margin=margin, rotate=True)
    bpy.ops.object.mode_set(mode="OBJECT")
    obj["custom_uv"] = True
    sums = {}
    uvl = me.uv_layers.active.data
    for p in me.polygons:
        pts = [uvl[i].uv for i in p.loop_indices]
        uv_area = abs(sum(a.x * b.y - b.x * a.y for a, b in zip(pts, pts[1:] + pts[:1]))) / 2
        u, a = sums.get(weights[p.index], (0.0, 0.0))
        sums[weights[p.index]] = (u + uv_area, a + p.area)
    print(f"[dsart] {obj.name} texels per stud: " + ", ".join(
        f"weight {k} {math.sqrt(u / a) * size:.0f} ({a:.1f} sq studs)" for k, (u, a) in sorted(sums.items()) if a))


def bake(obj, name, out_dir, size=1024, samples=32, emit=()):
    """Bakes every material on obj into <name>_Color/_Normal/_Rough.png. Returns {kind: image}.

    emit: names of materials that glow (a lamp's lens). If given, also bakes <name>_Emissive.png, a mask that is
    white on those materials and black elsewhere, for a SurfaceAppearance's EmissiveMaskContent.
    An object with the custom property "custom_uv" keeps the UVs its build gave it (the shirt gives its chest patch
    more texels than the inside of the fabric).
    """
    if not obj.get("custom_uv"):
        unwrap(obj)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    images, targets = {}, []
    for kind, space in (("Color", "sRGB"), ("Normal", "Non-Color"), ("Rough", "Non-Color")):
        img = bpy.data.images.new(f"{name}_{kind}", size, size, alpha=False)
        img.colorspace_settings.name = space
        images[kind] = img
    for mat in obj.data.materials:
        # A separate transparent shell exports uniform opacity. Bake its full
        # albedo, without multiplying by the preview shader's view-dependent alpha.
        if "baked_alpha" in obj and mat.name == obj.get("pane_material"):
            for shader in mat.node_tree.nodes:
                if shader.type == "BSDF_PRINCIPLED":
                    alpha = shader.inputs["Alpha"]
                    for link in list(alpha.links):
                        mat.node_tree.links.remove(link)
                    alpha.default_value = 1.0
        targets.append((mat, mat.node_tree.nodes.new("ShaderNodeTexImage")))
    for kind, btype in (("Color", "DIFFUSE"), ("Rough", "ROUGHNESS"), ("Normal", "NORMAL")):
        for mat, node in targets:
            node.image = images[kind]
            for n in mat.node_tree.nodes:
                n.select = False
            node.select = True
            mat.node_tree.nodes.active = node
        activate(obj)
        options = {"type": btype, "margin": 8, "use_clear": True}
        if btype == "DIFFUSE":
            options["pass_filter"] = {"COLOR"}
        if btype == "NORMAL":
            options["normal_space"] = "TANGENT"
        with _only(obj):
            bpy.ops.object.bake(**options)
        images[kind].filepath_raw = os.path.join(out_dir, f"{name}_{kind}.png")
        images[kind].file_format = "PNG"
        images[kind].save()
        print(f"[dsart] baked {kind}")
    if emit:
        _bake_emit_mask(obj, name, out_dir, size, targets, set(emit))
    for mat, node in targets:
        mat.node_tree.nodes.remove(node)
    return images


def _bake_emit_mask(obj, name, out_dir, size, targets, glowing):
    """Same UVs as the other maps: each material's output is swapped for white or black emission, baked, put back.
    A material that glows in a pattern (thin cracks, not the whole material) has a node named "EmitMask" whose first
    output is the mask (0..1): that is baked instead of plain white or black."""
    img = bpy.data.images.new(f"{name}_Emissive", size, size, alpha=False)
    img.colorspace_settings.name = "Non-Color"
    swaps = []
    for mat, node in targets:
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        node.image = img
        for n in nodes:
            n.select = False
        node.select = True
        nodes.active = node
        out = next(n for n in nodes if n.type == "OUTPUT_MATERIAL")
        old = out.inputs["Surface"].links[0].from_socket
        em = nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (1, 1, 1, 1) if mat.name in glowing else (0, 0, 0, 1)
        pattern = nodes.get("EmitMask")
        if pattern is not None:
            links.new(pattern.outputs[0], em.inputs["Color"])
        em.inputs["Strength"].default_value = 1.0
        links.new(em.outputs["Emission"], out.inputs["Surface"])
        swaps.append((mat, out, old, em))
    activate(obj)
    with _only(obj):
        bpy.ops.object.bake(type="EMIT", margin=8, use_clear=True)
    for mat, out, old, em in swaps:
        mat.node_tree.links.new(old, out.inputs["Surface"])
        mat.node_tree.nodes.remove(em)
    img.filepath_raw = os.path.join(out_dir, f"{name}_Emissive.png")
    img.file_format = "PNG"
    img.save()
    print(f"[dsart] baked Emissive ({', '.join(sorted(glowing))})")


def use_baked(obj, name, images):
    """Swaps the procedural materials for one material that reads the baked maps (what Roblox will show)."""
    mat = bpy.data.materials.new(name)
    if mat.node_tree is None:
        mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tex = {}
    for kind in ("Color", "Normal", "Rough"):
        tex[kind] = nodes.new("ShaderNodeTexImage")
        tex[kind].image = images[kind]
    links.new(tex["Color"].outputs["Color"], bsdf.inputs["Base Color"])
    links.new(tex["Rough"].outputs["Color"], bsdf.inputs["Roughness"])
    nmap = nodes.new("ShaderNodeNormalMap")
    links.new(tex["Normal"].outputs["Color"], nmap.inputs["Color"])
    links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Metallic"].default_value = 0.0
    if "baked_alpha" in obj:
        bsdf.inputs["Alpha"].default_value = obj["baked_alpha"]
        mat.surface_render_method = "DITHERED"
    mat.use_backface_culling = True          # exported as single-sided
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    for p in obj.data.polygons:
        p.material_index = 0


# ---------------------------------------------------------------- preview renders

VIEWS = {"front": (0, -1, 0), "side": (1, 0, 0), "back": (0, 1, 0), "threequarter": (0.62, -1, 0.08)}


def _world(color, strength):
    world = bpy.data.worlds.get("Preview") or bpy.data.worlds.new("Preview")
    if world.node_tree is None:
        world.use_nodes = True
    bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
    if bg is None:
        bg = world.node_tree.nodes.new("ShaderNodeBackground")
        out = next(n for n in world.node_tree.nodes if n.type == "OUTPUT_WORLD")
        world.node_tree.links.new(bg.outputs[0], out.inputs[0])
    bg.inputs["Color"].default_value = lin(color)
    bg.inputs["Strength"].default_value = strength
    bpy.context.scene.world = world
    return world


def _light(name, kind, loc, target, energy, color="#ffffff", size=3.0, spot_deg=45):
    data = bpy.data.lights.new(name, kind)
    data.energy = energy
    data.color = lin(color)[:3]
    if kind == "AREA":
        data.size = size
    if kind == "SPOT":
        data.spot_size = math.radians(spot_deg)
        data.spot_blend = 0.6
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return obj


def previews(obj, out_dir, prefix="preview", res=(600, 800), dark=False, views=None):
    """Renders the model (one object or a list) like the reference sheet (front, side, back, three-quarter, flat
    light, transparent background) plus <prefix>_dark.png: the three-quarter view in a dark room lit only by a warm
    headlamp. views: {name: direction to the camera} in place of VIEWS (a backpack is seen from behind)."""
    views = views or VIEWS
    os.makedirs(out_dir, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = "Standard"
    try:
        scene.view_settings.look = "None"
    except TypeError:
        pass
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    lo, hi = bounds(obj)
    center, size = (lo + hi) / 2, hi - lo
    aspect = res[0] / res[1]
    corners = [Vector((x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]

    _world("#ffffff", 0.75)
    # a big model (a lift car) gets its camera and key light moved out with it, or the light sits inside it
    dist = max(10.0, size.length)
    k = dist / 10.0
    key = _light("Key", "AREA", center + Vector((-4, -6, 5)) * k, center, 260 * k * k, "#fff4e8", size=6 * k)
    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.type = "ORTHO"
    cam_data.clip_end = dist * 3
    cam = bpy.data.objects.new("PreviewCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    for view, direction in views.items():
        d = Vector(direction).normalized()
        right = d.cross(Vector((0, 0, 1))).normalized()
        width = 2 * max(abs((c - center).dot(right)) for c in corners)
        cam.location = center + d * dist
        cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
        # ortho_scale spans the longer side of the image
        cam_data.ortho_scale = (max(size.z, width / aspect) if aspect <= 1 else max(size.z * aspect, width)) * 1.08
        scene.render.film_transparent = True
        scene.render.filepath = os.path.join(out_dir, f"{prefix}_{view}.png")
        bpy.ops.render.render(write_still=True)
    if not dark:
        for o in (cam, key):
            bpy.data.objects.remove(o, do_unlink=True)
        return

    # the readability test: can you still read it in the dark, by headlamp?
    key.hide_render = True
    _world("#05070c", 1.0)
    d = Vector(views.get("threequarter", VIEWS["threequarter"])).normalized()
    lamp = _light("Headlamp", "SPOT", center + d * (dist / 2) + Vector((0, 0, 0.6)), center, 900 * k * k, "#ffd49a", spot_deg=40)
    rim = _light("Rim", "AREA", center + Vector((3, 5, 2)) * k, center, 60 * k * k, "#6f86c9", size=4 * k)
    cam.location = center + d * dist
    cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.film_transparent = False
    scene.render.filepath = os.path.join(out_dir, f"{prefix}_dark.png")
    bpy.ops.render.render(write_still=True)
    for o in (lamp, rim, cam, key):
        bpy.data.objects.remove(o, do_unlink=True)


# ---------------------------------------------------------------- export

def export_glb(objs, path):
    """GLB with the baked maps embedded; one mesh per object. glTF is Y-up, so Blender's (x, y, z) is written as
    (x, z, -y).

    What Roblox's importer does with it (seen with RustyPickaxe, 2026-12):
    - Size comes through 1:1 (1 Blender unit = 1 stud).
    - The model is turned 180 degrees: the Blender front (-Y) ends up facing Roblox's -Z (LookVector). In all, a
      Blender point (x, y, z) lands at Roblox (-x, z, y), so Blender +X is the wearer's left.
    - It adds a solid-white MetalnessMap (all metal) even though metallic is 0 here. Clear MetalnessMap after
      inserting any non-metal model.
    """
    objs = as_list(objs)
    for o in bpy.context.view_layer.objects.selected:
        if o is not None:
            o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    with bpy.context.temp_override(active_object=objs[0], object=objs[0], selected_objects=objs,
                                   selected_editable_objects=objs):
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True,
                                  export_apply=True)
