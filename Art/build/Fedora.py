"""The shop's fedora: chestnut felt, a long crease along the top, two pinches at the front and a plain dark band.

    py -3 Art/kit/make.py Fedora [--bake]
    py -3 Art/kit/hat_fit.py Fedora             the hat on the monkey with its bandana, close up

Measured from Vault/Reference Images/gear/hat_fedora.png, and placed as in hat_fedora_preview.png on the finished monkey
(out/Monkey/Monkey.glb, 4 studs tall), so it scales with the monkey. Heights below are above BASE, the spot where the
crown meets the brim; the front is -y. The head and hair fill the crown: the hat has no inside above its lining.
"""
import math

TEX_SIZE = 512
PREVIEW_RES = (900, 560)
VIEWS = {"front": (0, -1, 0.13), "side": (1, 0, 0.13), "back": (0, 1, 0.13), "threequarter": (0.80, -1, 0.28)}

BASE = (0.0, 0.176, 3.635)                       # low enough to rest on the head, with the lower part of the bandana showing
SCALE = 1.05                                     # the hat was drawn a little small for this head
TILT = 3.0                                       # degrees forward, as in the picture's side view: low on the forehead, clear of the hair behind
FELT, HOLLOW, BAND, LINING = "#9e4c25", "#6f2e0f", "#28140c", "#24140e"

# height, half width, front, back: the crown before it is creased and pinched. The front leans more than the back
CROWN = [(-0.10, 0.672, -0.700, 0.690), (0.00, 0.660, -0.675, 0.680), (0.15, 0.634, -0.634, 0.668), (0.29, 0.602, -0.592, 0.650),
         (0.43, 0.565, -0.550, 0.626), (0.57, 0.520, -0.505, 0.590), (0.69, 0.468, -0.450, 0.540), (0.77, 0.415, -0.385, 0.482),
         (0.83, 0.335, -0.290, 0.400), (0.87, 0.210, -0.140, 0.265)]
BAND_TOP = 0.272
COLUMNS = 48
CROWN_FACES = 1750                               # before the hidden part comes off
EDGE = {"side": 1.030, "front": 0.985, "back": 0.985}     # how far the brim reaches from the middle
CURL = {"side": 0.045, "front": 0.000, "back": -0.095}    # how much its edge rises or dips; behind, down over the hair
BACK_RISE = 0.060                                # the brim turns up a little behind, over the lock of hair at the back left
THICK = 0.058


def monkey(ds):
    """The monkey with its blue bandana, to see how the hat sits."""
    import os

    import bpy
    before = set(bpy.data.objects)
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for name in ("Monkey", "Bandana"):
        bpy.ops.import_scene.gltf(filepath=os.path.join(here, "out", name, name + ".glb"))
    new = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
    for o in new:
        if o.name.startswith("Bandana"):
            shader = next(n for n in o.data.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            for link in list(shader.inputs["Base Color"].links):
                o.data.materials[0].node_tree.links.remove(link)
            shader.inputs["Base Color"].default_value = ds.lin("#1f66f0")
    return new


def felt(ds, name, color, dark, reach, rough=0.9, hollow=None):
    """Plain cloth, darker in its hollows. Faces with no light at all are buried and stay bright, or they bleed out.
    Faint shade is left out: on a rounded edge it is only the flat facets, and shows as smudges."""
    g = ds.Graph(name)
    if hollow:
        depth = g.nodes.new("ShaderNodeAttribute")
        depth.attribute_name = "hollow"
        color = g.mix(color, hollow, g.maprange(depth.outputs["Fac"], 0.10, 1.0, 0.0, 0.62))
    ao = g.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 32
    ao.inputs["Distance"].default_value = reach
    shade = g.ramp(ao.outputs["AO"], [(0.0, "#ffffff"), (0.05, "#ffffff"), (0.30, dark), (0.84, "#ffffff"), (1.0, "#ffffff")])
    g.bsdf.inputs["Specular IOR Level"].default_value = 0.15       # felt does not shine; for the previews only
    return g.finish(g.mix(color, shade, 1.0, "MULTIPLY"), rough)


def build(out_dir):
    import bmesh
    import numpy as np
    from mathutils import Matrix, Vector

    import dsart as ds
    import sdfmesh as sm
    from human import Field, quads, smax, stack

    base = Vector((0, 0, 0))                                 # built round the middle, and put on the head at the end
    upright = stack([(z, 0.0, w, f, b) for z, w, f, b in CROWN], p=2.3, k=0.05)

    def plain(P):
        """The crown before it is creased. Its top slopes down towards the back, so the two front peaks stand out."""
        P = np.array(P, float)
        t, back = np.clip((P[:, 2] - 0.38) / 0.40, 0, 1), np.clip((P[:, 1] + 0.10) / 0.45, 0, 1)
        P[:, 2] += 0.075 * back * back * (3 - 2 * back) * t * t * (3 - 2 * t)
        return upright(P)

    crease = sm.Cone((0, -0.52, 0.735), (0, 0.06, 1.000), 0.080, 0.268)
    pinch = sm.Ellipsoid((0.340, -0.535, 0.550), (0.195, 0.225, 0.235), axis=(0, 0.25, 1))

    def crown_shape(P):
        return smax(smax(plain(P), -crease(P), 0.115), -pinch(P), 0.14)

    crown_f = Field(crown_shape, (-0.8, -0.8, -0.1), (0.8, 0.8, 1.0))
    plain_f = Field(plain, (-0.8, -0.8, -0.1), (0.8, 0.8, 1.0))
    turns = [2 * math.pi * i / COLUMNS for i in range(COLUMNS)]
    way = lambda a: np.array([math.sin(a), -math.cos(a), 0.0])           # 0 is the front

    def reach(field, z):
        """How far the surface is from the crown's axis at height z, for every column."""
        steps = np.linspace(0.0, 1.0, 1001)
        out = []
        for a in turns:
            inside = field(np.array([0, 0, z]) + steps[:, None] * way(a)) < 0
            out.append(steps[len(steps) - 1 - np.argmax(inside[::-1])])
        return out

    # ---- crown: even quads over the whole shape, then the part under the ribbon is taken off
    crown = quads("Crown", crown_f, CROWN_FACES, 0, h=0.025, tries=2)
    bm = bmesh.new()
    bm.from_mesh(crown.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if max(v.co.z for v in f.verts) < BAND_TOP - 0.03], context="FACES")
    for v in bm.verts:
        v.co += base
    bm.to_mesh(crown.data)
    bm.free()
    # how deep each point lies under the uncreased crown: the hollows are painted darker by it
    depth = -plain_f([v.co - base for v in crown.data.vertices])
    crown.data.attributes.new("hollow", "FLOAT", "POINT").data.foreach_set("value", np.clip(depth / 0.13, 0, 1).astype(np.float32))

    def rise(a):
        """How much higher the brim leaves the crown: nothing in front, BACK_RISE behind."""
        t = min(1.0, max(0.0, (0.3 - math.cos(a)) / 0.9))
        return BACK_RISE * t * t * (3 - 2 * t)

    # ---- band: follows the crown and stands off it a little
    rings = []
    for z, lift in ((BAND_TOP - 0.020, -0.015), (BAND_TOP - 0.002, 0.004), (BAND_TOP, 0.014), (BAND_TOP - 0.008, 0.023),
                    (BAND_TOP - 0.028, 0.027), (0.140, 0.028), (-0.035, 0.026)):
        rings.append([base + Vector(way(a) * (r + lift)) + Vector((0, 0, z + (rise(a) if z < 0 else 0))) for a, r in zip(turns, reach(plain_f, z))])
    band = ds.loft("Ribbon", rings, start=None, end=None)

    # ---- brim: over the top, round the edge, back underneath, and up inside to the lining
    foot = reach(plain_f, 0.0)

    def around(table, a):
        s, c = math.sin(a) ** 2, math.cos(a) ** 2
        return table["side"] * s + table["front" if math.cos(a) > 0 else "back"] * c

    def brim(a, r0, u, up):
        """A point u of the way from the crown (0) to the edge (1), up from the middle of the felt by up."""
        edge = around(EDGE, a) - THICK * 0.72
        r = r0 + (edge - r0) * u
        c = math.cos(a)
        t = min(1.0, max(0.0, -1.3 * c))
        w = c * c if c > 0 else t * t * (3 - 2 * t)                     # the dip behind reaches round to the lock of hair
        curl = CURL["side"] * (1 - w) + CURL["front" if c > 0 else "back"] * w
        z = curl * max(0.0, u) ** 1.5 - THICK / 2 + rise(a)
        return base + Vector(way(a) * r) + Vector((0, 0, z + up))

    half = THICK / 2
    section = [(-0.05, half), (0.22, half), (0.55, half), (0.82, half * 1.12), (0.95, half * 1.34)]
    rings = [[brim(a, r, u, up) for a, r in zip(turns, foot)] for u, up in section]
    roll = half * 1.45                                                   # the edge is a little fatter than the felt
    for deg in (64, 33, 0, -33, -64):
        t = math.radians(deg)
        rings.append([brim(a, r, 1.0, roll * math.sin(t)) + Vector(way(a) * roll * math.cos(t)) for a, r in zip(turns, foot)])
    rings += [[brim(a, r, u, -up) for a, r in zip(turns, foot)] for u, up in reversed(section[2:])]
    rings.append([brim(a, r, 0.0, -half) for a, r in zip(turns, foot)])
    outside = len(rings) - 1
    for inset, z, follow in ((0.050, -0.052, 1), (0.066, -0.035, 1), (0.085, 0.130, 0)):
        rings.append([base + Vector(way(a) * (r - inset)) + Vector((0, 0, z + follow * rise(a))) for a, r in zip(turns, foot)])
    brim_o = ds.loft("Brim", rings, mats=[0] * (outside + 1) + [1] * (len(rings) - outside - 2), start=None, end=base + Vector((0, 0, 0.150)))
    if brim_o.data.polygons[0].normal.z < 0:                 # loft guesses which side is out, and an open shape can fool it:
        brim_o.data.flip_normals()                           # the first face is the brim's top. Inside out, Roblox hides it

    mats = [felt(ds, "Felt", FELT, "#5a372a", 0.45, hollow=HOLLOW), felt(ds, "Band", BAND, "#a09088", 0.12, 0.8), felt(ds, "Lining", LINING, "#ffffff", 0.1)]
    ds.set_materials(crown, mats[:1])
    ds.set_materials(band, mats[1:2])
    ds.set_materials(brim_o, [mats[0], mats[2]])
    hat = ds.join([crown, band, brim_o], "Fedora")
    hat.data.transform(Matrix.Translation(BASE) @ Matrix.Rotation(math.radians(TILT), 4, "X") @ Matrix.Scale(SCALE, 4))
    ds.smooth(hat, 60)

    names = [m.name for m in hat.data.materials]

    def detail(face):
        kind = names[face.material_index]
        if kind == "Lining":
            return 0.25
        if kind == "Band":
            return 0.90
        return 0.70 if face.normal.z < -0.5 else 1.0
    ds.unwrap_weighted(hat, detail, size=TEX_SIZE)
    return hat
