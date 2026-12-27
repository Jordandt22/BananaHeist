"""The guards' side-handle baton: 2.6 studs long, a navy shaft, black ribbed grips and brass bands.

    py -3 Art/kit/make.py GuardBaton [--bake]

Measured from Vault/Reference Images/map/guard_baton.png. The shaft points up (+Z), the side handle forward (-Y); the origin
is in the middle of the straight grip, where the hand holds it. One mesh.
Numbers below are pixels of the sheet: heights down the sheet, distances from the shaft's middle line; K makes them studs.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

TEX_SIZE = 1024
PREVIEW_RES = (620, 1000)
VIEWS = {"front": (1, 0, 0), "side": (0, -1, 0), "back": (-1, 0, 0), "threequarter": (0.69, -0.72, 0.09)}

LENGTH = 2.6                                     # studs, tip to cap
TOP, BOTTOM = 23, 1000.5
K = LENGTH / (BOTTOM - TOP)
GRIP, SIDE = 860, 669                            # the origin; the side handle's middle line
SEGS, SIDE_SEGS, KNOB_SEGS = 24, 20, 30

(NAVY, BLACK, BRASS) = range(3)

POINTS = {"Grip": (0.0, 0.0, 0.0), "Tip": (0.0, 0.0, (GRIP - TOP) * K), "SideHandle": (0.0, -120 * K, (GRIP - SIDE) * K)}

# (height or distance, radius)
SHAFT = [(25, 10.5), (31, 21.8), (40, 29.6), (52, 34.5), (68, 35.8), (250, 36.2), (480, 36.8), (600, 37.2), (748, 37.6)]
BAND = [(741.4, 36), (741.6, 39.2), (743.6, 42.0), (747, 43.0), (765, 43.0), (768.4, 42.0), (770.4, 39.2), (770.6, 35)]
RIDGES = [768, 796, 822, 848, 874.5, 901, 927.5, 956]
CAP = [(954.2, 37), (954.4, 40.5), (957, 42.8), (964, 43.6), (971, 43.2), (978, 40.8), (985, 36.2), (991, 29.8), (996, 21.5), (999.3, 11.5)]
SIDE_RIDGES = [62.6, 86, 108, 131, 153, 176]
KNOB = [(179, 31.0), (181.5, 31.2), (184.3, 34.0), (187, 40.2), (190.5, 46.2), (196, 50.8), (204, 52.5), (212, 50.8), (220, 45.6), (227, 37.8), (233, 26.5), (236.9, 13.5)]
STEM, FILLET, BENDS = 30.6, 21, 5                # the navy root of the side handle, and how softly it grows out of the shaft


def ribbed(marks, low, high):
    """The outline of a ribbed grip: a groove at every mark, a round rib between two."""
    out = [(marks[0], low)]
    for a, b in zip(marks, marks[1:]):
        out += [(a + 0.13 * (b - a), low + 0.68 * (high - low)), (a + 0.36 * (b - a), high), (a + 0.64 * (b - a), high), (b - 0.13 * (b - a), low + 0.68 * (high - low)), (b, low)]
    return out


def build(out_dir):
    import bmesh
    import numpy as np
    from mathutils import Vector

    import dsart as ds

    parts, mats = [], paints(ds)

    def up(name, profile, mat, start=None, end=None):
        rings = [[Vector((r * K * math.sin(2 * math.pi * i / SEGS), r * K * math.cos(2 * math.pi * i / SEGS), (GRIP - h) * K)) for i in range(SEGS)] for h, r in profile]
        parts.append(ds.loft(name, rings, [mat] * (len(rings) - 1), start, end))

    def forward(name, profile, mat, segs, start=None, end=None):
        rings = [[Vector((r * K * math.sin(2 * math.pi * i / segs), -d * K, (GRIP - SIDE) * K + r * K * math.cos(2 * math.pi * i / segs))) for i in range(segs)]
                 for d, r in profile]
        parts.append(ds.loft(name, rings, [mat] * (len(rings) - 1), start, end))

    up("Shaft", SHAFT, NAVY, start=(0, 0, (GRIP - TOP) * K))
    up("Band", BAND, BRASS)
    up("Grip", ribbed(RIDGES, 35.6, 40.0), BLACK)
    up("Cap", CAP, BRASS, end=(0, 0, (GRIP - BOTTOM) * K))
    forward("SideGrip", ribbed(SIDE_RIDGES, 28.8, 31.8), BLACK, SIDE_SEGS)
    forward("Knob", [(175, 28.6)] + KNOB, BLACK, KNOB_SEGS, end=(0, -238.3 * K, (GRIP - SIDE) * K))

    # the root of the side handle: a soft bend from its round stem down onto the shaft. It ends exactly on the shaft.
    def on_shaft(phi, z, r=0.0):
        r += float(np.interp(SIDE - z, [h for h, _ in SHAFT], [q for _, q in SHAFT]))
        return Vector((r * math.sin(phi), r * math.cos(phi), z))      # across, along the side handle, up the shaft

    rows = [[] for _ in range(BENDS + 4)]
    wide = SHAFT[-2][1]
    for i in range(SIDE_SEGS):
        t = 2 * math.pi * i / SIDE_SEGS
        phi = math.asin(STEM * math.sin(t) / wide)
        corner = on_shaft(phi, STEM * math.cos(t))
        soft = FILLET * (math.cos(t) ** 2 + 0.55 * math.sin(t) ** 2)
        # straight away from the stem, measured on the rolled-out shaft
        run = Vector((math.sin(t), math.cos(t)))
        end = on_shaft(phi + run.x * soft / wide, corner.z + run.y * soft)
        begin = Vector((corner.x, max(corner.y + soft, 0), corner.z))
        rows[0].append(Vector((corner.x * 0.93, 61.0, corner.z * 0.93)))
        rows[1].append(Vector((corner.x, 63.2, corner.z)))
        for k in range(BENDS + 1):
            u = k / BENDS
            rows[2 + k].append(begin * (1 - u) ** 2 + corner * 2 * u * (1 - u) + end * u * u)
        rows[-1].append(on_shaft(phi + run.x * soft / wide, end.z, -3))
    parts.append(ds.loft("Root", [[Vector((x * K, -d * K, (GRIP - SIDE) * K + z * K)) for x, d, z in row] for row in rows], [NAVY] * (len(rows) - 1), None, None))

    print("[make] triangles:", {o.name: ds.tris(o) for o in parts})
    for o in parts:
        ds.set_materials(o, mats)
        ds.smooth(o, 60)
        ds.mark_piece(o, 0)
    baton = ds.join(parts, "GuardBaton")
    bm = bmesh.new()
    bm.from_mesh(baton.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], ngon_method="EAR_CLIP")
    bm.to_mesh(baton.data)
    bm.free()

    from Van import in_sight
    seen = in_sight(baton)
    ds.unwrap_weighted(baton, lambda f: 1.0 if seen[f.index] else 0.12, margin=0.004, size=TEX_SIZE)
    return baton


def paints(ds):
    """In slot order. No painted light from above: the baton turns every way in a guard's hand."""
    def shaded(name, base, edge, rough, dark, reach):
        g = ds.Graph(name)
        color = g.mix(base, edge, g.math("MULTIPLY", g.edge(0.02), 0.6)) if edge else g.mix(base, base, 0.0)
        ao = g.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 16
        ao.inputs["Distance"].default_value = reach
        # a face with no light at all is buried in another shape: it stays bright, or it bleeds dark along the join
        shade = g.ramp(ao.outputs["AO"], [(0.0, "#ffffff"), (0.03, "#ffffff"), (0.10, dark), (0.85, "#ffffff"), (1.0, "#ffffff")])
        return g.finish(g.mix(color, shade, 1.0, "MULTIPLY"), rough)

    return [shaded("Navy", "#212b4c", None, 0.45, "#a4a8c0", 0.07), shaded("Black", "#272729", "#3c3c40", 0.62, "#4c4c50", 0.05),
            shaded("Brass", "#eeb416", "#ffd23c", 0.30, "#a8701c", 0.05)]
