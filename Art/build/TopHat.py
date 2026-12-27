"""The shop's top hat: a tall flared black crown, one yellow ribbon and a thick brim that curls up at the sides and behind.

    py -3 Art/kit/make.py TopHat [--bake]
    py -3 Art/kit/hat_fit.py TopHat             the hat on the monkey with its bandana, close up

Measured from Vault/Reference Images/gear/hat_top.png, and placed as in hat_top_preview.png on the finished monkey
(out/Monkey/Monkey.glb, 4 studs tall), so it scales with the monkey. Heights below are above BASE, the spot where the
crown meets the brim in front; the front is -y. The head and hair fill the crown: the hat has no inside above its lining.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

TEX_SIZE = 512
PREVIEW_RES = (900, 800)
VIEWS = {"front": (0, -1, 0.03), "side": (1, 0, 0.03), "back": (0, 1, 0.03), "threequarter": (0.62, -1, 0.42)}

BASE = (0.0, 0.085, 3.655)                       # a little forward, so the front hair fits in; the bandana shows below the brim
BLACK, RIBBON, LINING = "#100f0f", "#ffcf00", "#0c0b0b"

PX = 0.00326                                     # studs per pixel of the reference sheet
# height, half width in pixels: the crown from the brim up. The rim is widest near the top and well rounded
CROWN = [(-14, 184.0), (40, 184.0), (74, 183.8), (103, 184.3), (155, 189.0), (205, 196.5), (250, 205.5), (285, 215.0), (312, 224.3), (330, 230.6),
         (343, 233.7), (354, 234.3), (364, 232.0), (373, 226.8), (381, 218.5), (388, 206.0), (394, 188.0), (399, 162.0), (402.5, 125.0), (404.5, 70.0)]
LIFT = 17                                        # the brim has to ride over the lock of hair and hides some ribbon, so ribbon and crown stand taller
CROWN = [(h + LIFT * (h > 100), w) for h, w in CROWN]
TOP = 405 + LIFT
SHALLOW = 0.95                                   # the crown's top is a little less deep than wide; its foot is round
BAND_TOP = (82 + LIFT) * PX
COLUMNS = 52
EDGE = {"side": 0.857, "front": 0.865, "back": 0.850}     # how far the brim reaches from the middle
FOOT_Z = -0.060                                  # the middle of the brim where it leaves the crown, in front
BACK_RISE = 0.155                                # how much higher it leaves the crown behind: over the lock of hair at the back left
EDGE_Z = {"side": 0.115, "front": -0.055, "back": 0.075}  # the middle of the brim's edge
HALF, ROLL = 0.060, 0.086                        # half the brim's thickness at the crown and at its edge


def monkey(ds):
    from Fedora import monkey as wearer
    return wearer(ds)


def step(x, lo, hi):
    """0 below lo, 1 above hi, smooth in between."""
    t = min(1.0, max(0.0, (x - lo) / (hi - lo)))
    return t * t * (3 - 2 * t)


def cloth(ds, name, color, dark, reach, rough):
    """Plain cloth, darker where parts meet. Faces with no light at all are buried and stay bright, or they bleed out."""
    g = ds.Graph(name)
    ao = g.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 32
    ao.inputs["Distance"].default_value = reach
    shade = g.ramp(ao.outputs["AO"], [(0.0, "#ffffff"), (0.05, "#ffffff"), (0.30, dark), (0.84, "#ffffff"), (1.0, "#ffffff")])
    return g.finish(g.mix(color, shade, 1.0, "MULTIPLY"), rough)


def build(out_dir):
    from mathutils import Matrix, Vector

    import dsart as ds

    turns = [2 * math.pi * i / COLUMNS for i in range(COLUMNS)]           # 0 is the front

    def at(a, r, z, deep=1.0):
        return Vector((math.sin(a) * r, -math.cos(a) * r * deep, z))

    def deep(z):
        return 1.0 - (1.0 - SHALLOW) * step(z, 0.25, 1.0)

    def crown_r(z):
        rows = [(h * PX, w * PX) for h, w in CROWN]
        for (z0, r0), (z1, r1) in zip(rows, rows[1:]):
            if z <= z1:
                return r0 + (r1 - r0) * max(0.0, (z - z0) / (z1 - z0))
        return rows[-1][1]

    def outward(obj, face, axis):
        """loft guesses which side is out, and an open shape can fool it: this face must look along axis."""
        if obj.data.polygons[face].normal.dot(Vector(axis)) < 0:
            obj.data.flip_normals()

    # ---- how high the brim's middle lies at the crown and at the edge, all the way round
    def foot_z(a):
        """Nearly one straight slope from front to back, as in the picture's side view."""
        return FOOT_Z + BACK_RISE * ((1 - math.cos(a)) / 2) ** 1.3

    def edge_z(a):
        front, side, back = EDGE_Z["front"], EDGE_Z["side"], EDGE_Z["back"]
        return front + (back - front) * (1 - math.cos(a)) / 2 + (side - (front + back) / 2) * abs(math.sin(a)) ** 3.2

    # ---- crown: open at the foot, which stays inside the brim
    rings = [[at(a, w * PX, h * PX if h > 0 else foot_z(a), deep(h * PX)) for a in turns] for h, w in CROWN]
    crown = ds.loft("Crown", rings, start=None, end=Vector((0, 0, TOP * PX)))
    outward(crown, 0, (0, -1, 0))

    # ---- brim: over the top, round the thick edge, back underneath, and up inside to the lining
    def edge_r(a):
        s, c = math.sin(a) ** 2, math.cos(a) ** 2
        return EDGE["side"] * s + EDGE["front" if math.cos(a) > 0 else "back"] * c

    # ---- ribbon: stands off the crown a little; its lower end stays inside the brim
    rings = []
    for z, lift in ((BAND_TOP - 0.018, -0.012), (BAND_TOP, 0.003), (BAND_TOP - 0.004, 0.011), (BAND_TOP - 0.016, 0.014), (0.130, 0.014), (None, 0.014)):
        rings.append([at(a, crown_r(z if z is not None else 0.0) + lift, z if z is not None else foot_z(a)) for a in turns])
    ribbon = ds.loft("Ribbon", rings, start=None, end=None)
    outward(ribbon, 3 * COLUMNS, (0, -1, 0))

    foot = crown_r(0.0)

    def brim(a, u, up):
        """A point u of the way from the crown (0) to the middle of the rolled edge (1), up from the brim's middle by up."""
        r = foot + (edge_r(a) - ROLL - foot) * u
        return at(a, r, foot_z(a) + (edge_z(a) - foot_z(a)) * max(0.0, u) ** 1.9 + up)

    def thick(u):
        return HALF + (ROLL - HALF) * step(u, 0.1, 1.0)

    rows = [-0.06, 0.22, 0.46, 0.70, 0.88]
    rings = [[brim(a, u, thick(u)) for a in turns] for u in rows]
    for deg in (82, 52, 22, -8, -38, -68):
        t = math.radians(deg)
        rings.append([brim(a, 1.0, ROLL * math.sin(t)) + at(a, ROLL * math.cos(t), 0.0) for a in turns])
    rings += [[brim(a, u, -thick(u)) for a in turns] for u in (0.88, 0.62, 0.32, 0.0)]
    outside = len(rings) - 1
    for inset, z, follow in ((0.040, -0.040, 1), (0.055, -0.020, 1), (0.075, 0.190, 0)):
        rings.append([at(a, foot - inset, z + (foot_z(a) if follow else 0.0)) for a in turns])
    brim_o = ds.loft("Brim", rings, mats=[0] * (outside + 1) + [1] * (len(rings) - outside - 2), start=None, end=Vector((0, 0, 0.205)))
    outward(brim_o, 0, (0, 0, 1))

    mats = [cloth(ds, "Black", BLACK, "#8a8684", 0.20, 0.50), cloth(ds, "Yellow", RIBBON, "#eeb445", 0.12, 0.55), cloth(ds, "Lining", LINING, "#ffffff", 0.1, 0.9)]
    ds.set_materials(crown, mats[:1])
    ds.set_materials(ribbon, mats[1:2])
    ds.set_materials(brim_o, [mats[0], mats[2]])
    hat = ds.join([crown, ribbon, brim_o], "TopHat")
    hat.data.transform(Matrix.Translation(BASE))
    ds.smooth(hat, 60)

    names = [m.name for m in hat.data.materials]

    def detail(face):
        kind = names[face.material_index]
        if kind == "Lining":
            return 0.25
        if kind == "Yellow":
            return 1.0
        return 0.70 if face.normal.z < -0.5 else 0.92
    ds.unwrap_weighted(hat, detail, size=TEX_SIZE)
    return hat
