"""The shop's propeller cap: a round cap with red and blue panels, a short thick red visor and a yellow propeller on a post.

    py -3 Art/kit/make.py PropellerCap [--bake]
    py -3 Art/kit/hat_fit.py PropellerCap       the cap on the monkey with its bandana, close up

Measured from Vault/Reference Images/gear/hat_propeller.png, and placed as in hat_propeller_preview.png on the finished
monkey (out/Monkey/Monkey.glb, 4 studs tall), so it scales with the monkey. Built round its own axis, height 0 at the rim,
the front is -y; then tipped forward and moved to BASE. The propeller (ball and blades) becomes a mesh of its own,
"Propeller", on the same maps, so the game can turn it about the cap's axis. The post stays with the cap.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

TEX_SIZE = 512
PREVIEW_RES = (900, 800)
VIEWS = {"front": (0, -1, 0.03), "side": (1, 0, 0.03), "back": (0, 1, 0.03), "threequarter": (0.62, -1, 0.42)}

BASE = (0.0, 0.12, 3.47)                         # low on the head (the creator: lower); a strip of the bandana, the player's colour, still shows
TILT = 1.5                                       # degrees forward
RED, BLUE, YELLOW, LINING = "#e3141f", "#0a3fd0", "#ffc400", "#0c1430"

PX = 0.00339                                     # studs per pixel of the reference sheet
WIDE, LOW, HIGH = 0.785, 45 * PX, 0.93           # the dome: half its width, where it starts to close, its top; a little wider
                                                 # and lower than the picture (224 and 293 pixels), to go over the head and the bandana
DEEP = 0.95                                      # a little less deep than wide
CLOTH = 0.05
LOCK_AT, LOCK_RISE, LOCK_WIDE = 230.0, 0.28, 32.0  # the rim rises round the lock of hair at the back left: where, how high, how far to each side
FRONT_RISE = 0.045                               # and a little at the front, under the visor, so the bandana shows
SEAM = 41.0                                      # degrees from the front and from the back where red meets blue
VISOR_TO, VISOR_REACH = 55.0, 0.375              # how far round it goes to each side, how far it sticks out
VISOR_BEND = 0.235                               # how far its ends bend down (the creator: curve it more)
BALL_Z, BALL_R = HIGH + 50 * PX, 23 * PX
# a blade: distance from the axis and half its height as seen from the front, in pixels
BLADE = [(12, 8.0), (30, 9.5), (52, 13.5), (76, 18.5), (98, 22.5), (114, 23.5), (125, 21.5), (132, 16.5), (136.5, 9.5)]
BLADE_END, PITCH, BLADE_UP = 138.5, 25.0, 4.0


def monkey(ds):
    from Fedora import monkey as wearer
    return wearer(ds)


def step(x, lo, hi):
    """0 below lo, 1 above hi, smooth in between."""
    t = min(1.0, max(0.0, (x - lo) / (hi - lo)))
    return t * t * (3 - 2 * t)


def power(x, p):
    return math.copysign(abs(x) ** p, x)


def cloth(ds, name, color, dark, reach, rough, seams=False):
    """Plain cloth, darker where parts meet and along the seams. Faces with no light at all are buried and stay bright,
    or they bleed out."""
    g = ds.Graph(name)
    if seams:
        near = g.nodes.new("ShaderNodeAttribute")
        near.attribute_name = "seam"
        color = g.mix(color, dark, g.maprange(near.outputs["Fac"], 0.80, 0.97, 0.0, 0.55), "MULTIPLY")
    ao = g.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 32
    ao.inputs["Distance"].default_value = reach
    shade = g.ramp(ao.outputs["AO"], [(0.0, "#ffffff"), (0.05, "#ffffff"), (0.30, dark), (0.84, "#ffffff"), (1.0, "#ffffff")])
    return g.finish(g.mix(color, shade, 1.0, "MULTIPLY"), rough)


def build(out_dir):
    from mathutils import Matrix, Vector

    import dsart as ds

    # columns that end exactly on the seams: 12 to each of the four panels, closer together near the lock of hair
    marks = [-SEAM, SEAM, 180 - SEAM, 180 + SEAM, 360 - SEAM]
    spread = [lambda t: t, lambda t: t, lambda t: 1 - (1 - t) ** 1.2, lambda t: t ** 1.2]
    turns = [math.radians(a + (b - a) * near(i / 12)) for a, b, near in zip(marks, marks[1:], spread) for i in range(12)]
    n = len(turns)

    def at(a, r, z):
        return Vector((math.sin(a) * r, -math.cos(a) * r * DEEP, z))

    def dome_r(z):
        x = min(1.0, max(0.0, (z - LOW) / (HIGH - LOW)))
        return WIDE * ((1 - x ** 2.15) ** 0.49 - 0.018 * step(LOW - z, 0.0, LOW))

    def lifted(a, h):
        """The height h above the rim, higher where the rim arches: round the lock of hair and under the visor."""
        lock, front = (abs((math.degrees(a) - to + 180) % 360 - 180) for to in (LOCK_AT, 0.0))
        rise = LOCK_RISE * (1 - step(lock, 0.25 * LOCK_WIDE, LOCK_WIDE)) + FRONT_RISE * (1 - step(front, 12.0, 58.0))
        return h + rise * max(0.0, 1 - max(0.0, h) / 0.50)

    # ---- cap: lining, round the hem, up the outside
    rings, mats = [], []
    for h, inset in ((0.235, CLOTH + 0.03), (0.200, CLOTH), (0.035, CLOTH), (0.004, 0.038), (0.000, 0.022), (0.014, 0.006), (0.042, 0.0)):
        rings.append([at(a, dome_r(lifted(a, h)) - inset, lifted(a, h)) for a in turns])
    for deg in (0, 7, 14, 21, 28, 35, 42, 49, 55.5, 61.5, 67, 72, 77, 82):
        h = LOW + (HIGH - LOW) * math.sin(math.radians(deg))
        rings.append([at(a, dome_r(lifted(a, h)), lifted(a, h)) for a in turns])
    LINED = 2                                    # segments of lining before the hem starts
    cap = ds.loft("Cap", rings, mats=[2] * LINED + [0] * (len(rings) - 1 - LINED), start=Vector((0, 0, 0.245)), end=Vector((0, 0, HIGH)))
    for i, face in enumerate(cap.data.polygons):
        if face.material_index == 0:             # columns 0 to 11 are the front panel, 24 to 35 the back one
            face.material_index = 1 if (i % n) // 12 % 2 else 0
    seam = [0.0] * len(cap.data.vertices)
    for ring in range(LINED + 1, len(rings)):
        for j in range(0, n, 12):
            seam[ring * n + j] = 1.0
    cap.data.attributes.new("seam", "FLOAT", "POINT").data.foreach_set("value", seam)

    # ---- visor: slices round the front, each a rounded wedge from inside the cap's wall to the visor's edge
    def visor_mid(u, side):
        """Half way through the visor's thickness: u from the wall to the edge; it bends down towards both ends."""
        return 0.215 + (0.155 - 0.215) * u - VISOR_BEND * side ** 1.9

    def slice_at(t):
        """t from -1 to 1, one end of the visor to the other."""
        a, side = math.radians(VISOR_TO) * t, abs(t)
        reach = 0.03 + VISOR_REACH * (1 - side ** 2.1) ** 0.72
        close = (1 - max(0.0, (side - 0.50) / 0.50) ** 2.4) ** 0.5            # rounds the ends off
        ring = []
        for k in range(14):
            w = 2 * math.pi * k / 14
            u, v = 0.5 + 0.5 * power(math.cos(w), 0.75), power(math.sin(w), 0.80)
            half = (0.168 + (0.084 - 0.168) * u) * (1 - 0.36 * side ** 2) * close
            z = visor_mid(u, side) + v * half
            ring.append(at(a, dome_r(z) - 0.03 + reach * u, z))
        return ring

    slices = [slice_at(t) for t in (-0.985, -0.94, -0.87, -0.77, -0.62, -0.42, -0.21, 0.0, 0.21, 0.42, 0.62, 0.77, 0.87, 0.94, 0.985)]
    tips = [at(math.radians(VISOR_TO) * t, WIDE - 0.01, visor_mid(0.3, 1.0)) for t in (-1.0, 1.0)]
    visor = ds.loft("Visor", slices, start=tips[0], end=tips[1])

    # ---- post
    round16 = [2 * math.pi * i / 16 for i in range(16)]
    rows = [(HIGH - 0.050, 0.074), (HIGH + 0.004, 0.066), (HIGH + 0.018, 0.061), (BALL_Z - 0.075, 0.051), (BALL_Z - 0.020, 0.048)]
    post = ds.loft("Post", [[Vector((math.sin(a) * r, -math.cos(a) * r, z)) for a in round16] for z, r in rows])

    # ---- propeller: a ball and two paddles, one the other turned half round, so it is the same from both sides
    rows = [(BALL_R * math.sin(math.radians(d)), BALL_R * math.cos(math.radians(d))) for d in (-66, -42, -18, 6, 30, 52, 72)]
    ball = ds.loft("Ball", [[Vector((math.sin(a) * r, -math.cos(a) * r, BALL_Z + z)) for a in round16] for z, r in rows],
                   start=Vector((0, 0, BALL_Z - BALL_R)), end=Vector((0, 0, BALL_Z + BALL_R)))
    p = math.radians(PITCH)
    slant = Matrix.Rotation(-math.radians(BLADE_UP), 4, "Y")
    paddle = []
    for x, tall in BLADE:
        chord, thick, ring = 1.50 * tall * PX, 0.85 * tall * PX, []
        for k in range(12):
            w = 2 * math.pi * k / 12
            c, t = math.cos(w) * chord, math.sin(w) * thick
            ring.append(Matrix.Translation((0, 0, BALL_Z)) @ slant @ Vector((x * PX, c * math.cos(p) - t * math.sin(p), c * math.sin(p) + t * math.cos(p))))
        paddle.append(ring)
    ends = [Matrix.Translation((0, 0, BALL_Z)) @ slant @ Vector((x * PX, 0, 0)) for x in (8, BLADE_END)]
    half = Matrix.Rotation(math.pi, 4, "Z")
    blades = [ds.loft("Blade", paddle, start=ends[0], end=ends[1]),
              ds.loft("Blade2", [[half @ q for q in ring] for ring in paddle], start=half @ ends[0], end=half @ ends[1])]

    red, blue = cloth(ds, "Red", RED, "#8c4a52", 0.20, 0.62, seams=True), cloth(ds, "Blue", BLUE, "#56609a", 0.20, 0.62, seams=True)
    lining, yellow = cloth(ds, "Lining", LINING, "#ffffff", 0.1, 0.9), cloth(ds, "Yellow", YELLOW, "#e0a040", 0.10, 0.50)
    ds.set_materials(cap, [red, blue, lining])
    ds.set_materials(visor, [red])
    for o in [post, ball] + blades:
        ds.set_materials(o, [yellow])
    parts = [cap, visor, post, ball] + blades
    for o in parts:
        ds.mark_piece(o, 1 if o in blades or o is ball else 0)
    hat = ds.join(parts, "PropellerCap")
    hat["pieces"] = "Propeller"
    hat.data.transform(Matrix.Translation(BASE) @ Matrix.Rotation(math.radians(TILT), 4, "X"))
    ds.smooth(hat, 60)

    names = [m.name for m in hat.data.materials]

    def detail(face):
        if names[face.material_index] == "Lining":
            return 0.25
        return 0.70 if face.normal.z < -0.6 else 1.0
    ds.unwrap_weighted(hat, detail, size=TEX_SIZE)
    return hat
