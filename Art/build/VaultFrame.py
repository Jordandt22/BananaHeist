"""The round steel frame the vault door shuts against, from Reference Images/map/scene_vault.png.

    py -3 Art/kit/make.py VaultFrame [--bake]

Same origin and directions as VaultDoor.py: the middle of the door, hall side to the front (-Y), vault side +Y.
Sizes are drawn at the size of VaultDoor.py and grow with it (times door.SCALE = 1.2, given in studs in brackets).
The floor is at z = FLOOR (-6.84). The wall it sits in hides between HALL (-2.04) and VAULT (-0.36), with a hole of
radius 7.2.
The way through is a circle filled up to a flat sill, wide enough for the guards. On the vault side the sill
dips to follow the bottom of the door, so nothing shows through when the door is shut.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import VaultDoor as door

PREVIEW_RES = (820, 780)
VIEWS = {"front": (0, -1, 0), "side": (1, 0, 0), "back": (0, 1, 0), "threequarter": (-0.62, -1, 0.25)}

FLOOR = -door.R - 0.1
VAULT, HALL = -0.30, -1.70                 # the two faces of the ring
OUTER = 6.90
HOLE_R, HOLE_Z = 5.404, -0.154              # the way through
SILL = FLOOR + 1.333                        # 1.6 studs up, 8.1 wide
SILL_HALF = math.sqrt(HOLE_R ** 2 - (SILL - HOLE_Z) ** 2)
RAMP = 2.4                                  # how far the ramp reaches into the hall
BOLT_AT, BOLT_R = 6.25, 0.40

GOLD, STEEL, PANEL = door.GOLD, door.STEEL, door.PANEL


def ring(ds):
    from mathutils import Vector
    a0 = math.atan2(SILL - HOLE_Z, SILL_HALF)               # the hole's corner, as an angle from +x
    b0 = math.asin(FLOOR / OUTER)                           # where the outside meets the floor
    n = 64
    path = [((SILL_HALF, FLOOR), (OUTER * math.cos(b0), FLOOR))]
    for i in range(n + 1):
        t = i / n
        a = a0 + (math.pi - 2 * a0) * t
        b1 = b0 + 0.10                                       # the outside starts a little above the floor here
        b = b1 + (math.pi - 2 * b1) * t
        path.append(((HOLE_R * math.cos(a), HOLE_Z + HOLE_R * math.sin(a)), (OUTER * math.cos(b), OUTER * math.sin(b))))
    path.append(((-SILL_HALF, FLOOR), (-OUTER * math.cos(b0), FLOOR)))
    rows = []
    for inner, outer in path:
        i, o = Vector((inner[0], 0, inner[1])), Vector((outer[0], 0, outer[1]))
        d = (o - i).normalized()
        y = lambda v: Vector((0, v, 0))
        rows.append([i + y(VAULT - 0.12), i + d * 0.035 + y(VAULT - 0.035), i + d * 0.12 + y(VAULT),
                     o - d * 0.16 + y(VAULT), o - d * 0.045 + y(VAULT - 0.045), o + y(VAULT - 0.16),
                     o + y(HALL + 0.16), o - d * 0.045 + y(HALL + 0.045), o - d * 0.16 + y(HALL),
                     i + d * 0.12 + y(HALL), i + d * 0.035 + y(HALL + 0.035), i + y(HALL + 0.12)])
    obj = ds.loft("Ring", rows, [STEEL] * (len(rows) - 1))
    door.drop(obj, lambda c, n: n.z < -0.9 and c.z < FLOOR + 0.01)
    return obj


def sill(ds):
    """The step between the two legs: ramp up from the hall, flat, then a dip that follows the door's edge."""
    from mathutils import Vector
    half = SILL_HALF + 0.05                                  # just inside the legs
    n = 24
    rows = []
    for i in range(n + 1):
        x = -half + 2 * half * i / n
        low = min(SILL - 0.02, -math.sqrt(door.R ** 2 - x * x) + 0.02)
        rows.append([Vector((x, y, z)) for y, z in ((HALL - RAMP, FLOOR), (HALL - RAMP, FLOOR + 0.05), (HALL - 0.10, SILL - 0.04),
                                                    (HALL + 0.10, SILL), (-1.50, SILL), (-1.40, SILL + (low - SILL) * 0.05),
                                                    (VAULT, low), (VAULT, FLOOR))])
    obj = ds.loft("Sill", rows, [STEEL] * n)
    door.drop(obj, lambda c, n: n.z < -0.9)
    return obj


def bolts(ds):
    out = []
    for a in range(-120, 121, 30):
        at = (BOLT_AT * math.sin(math.radians(a)), BOLT_AT * math.cos(math.radians(a)))
        out.append(door.dome(ds, f"HallBolt{a}", at, BOLT_R, 0.30, HALL))
        if a <= 30:                                          # the door folds back over the other side
            b = door.dome(ds, f"VaultBolt{a}", at, BOLT_R, 0.30, 0.0)
            for v in b.data.vertices:
                v.co.y = VAULT - v.co.y
            b.data.flip_normals()
            out.append(b)
    return out


def lip(ds):
    """A low collar on the vault side that the shut door sits in, so no light shows round it. It stops at the hinge."""
    from mathutils import Vector
    r0, r1, front, back, e, n = 5.67, 5.84, VAULT - 0.02, 0.18, 0.05, 72
    rows = []
    for i in range(n + 1):
        a = math.radians(34.8 + (360 - 2 * 34.8) * i / n)
        rows.append([Vector((r * math.cos(a), y, max(r * math.sin(a), FLOOR)))
                     for r, y in ((r0, front), (r0, back - e), (r0 + e, back), (r1 - e, back), (r1, back - e), (r1, front))])
    obj = ds.loft("Lip", rows, [STEEL] * n)
    door.drop(obj, lambda c, n: n.y < -0.9 or c.z < FLOOR + 1e-3)
    return obj


def bracket(ds):
    """The plate behind the hinge that ties it to the ring; its inner edge follows the round opening."""
    from mathutils import Vector
    x1, top, back, face, e, n = 5.80, 3.30, VAULT - 0.02, VAULT + 0.16, 0.06, 20
    rows = []
    for i in range(n + 1):
        z = -top + 2 * top * i / n
        x0 = max(math.sqrt(HOLE_R ** 2 - (z - HOLE_Z) ** 2) + 0.05, door.CUT + 0.06)     # and clears the shut door
        rows.append([Vector((x, y, z)) for x, y in ((x0, back), (x0, face - e), (x0 + e, face), (x1 - e, face), (x1, face - e), (x1, back))])
    obj = ds.loft("Bracket", rows, [STEEL] * n)
    door.drop(obj, lambda c, n: n.y < -0.9)
    return obj


def build(out_dir):
    import dsart as ds
    parts = [ring(ds), sill(ds), lip(ds), bracket(ds)] + bolts(ds)
    mats = door.paints(ds)
    for o in parts:
        ds.set_materials(o, mats)
    frame = ds.join(parts, "VaultFrame")
    ds.smooth(frame, 38)
    door.grow(frame)
    return frame
