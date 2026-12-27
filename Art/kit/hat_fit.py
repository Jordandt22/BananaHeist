"""A hat on the monkey with its bandana, close up, and a test that no hair or cloth comes through it. Renders only.

    py -3 Art/kit/hat_fit.py Fedora

The hat's build script shapes it on out/Monkey/Monkey.glb and gives monkey(ds). Pictures go to Art/out/<Name>/fit/.
"""
import importlib.util
import os
import subprocess
import sys

KIT = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(KIT)
BLENDER = os.environ.get("BLENDER", r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")
VIEWS = {"front": (0, -1, 0.03), "threequarter": (0.62, -1, 0.06), "side": (-1, 0, 0.03), "back": (0.35, 1, 0.12)}
LOW = 2.55                                       # the pictures show the monkey from this height up


def pokes(hat, wearer):
    """Where hair or cloth stands on top of the hat: hat straight below it and none above. Hair under the brim is fine."""
    import numpy as np
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree

    co, faces = [], []
    for o in hat:
        faces += [[i + len(co) for i in p.vertices] for p in o.data.polygons]
        co += [o.matrix_world @ v.co for v in o.data.vertices]
    tree, low, rng, spots = BVHTree.FromPolygons(co, faces), min(v.z for v in co), np.random.default_rng(1), {}
    for o in wearer:
        o.data.calc_loop_triangles()
        P = np.array([(o.matrix_world @ v.co)[:] for v in o.data.vertices])
        T = P[np.array([t.vertices[:] for t in o.data.loop_triangles])]
        T = T[T[:, :, 2].max(1) > low]
        area = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1)
        k, r = rng.choice(len(T), 60000, p=area / area.sum()), rng.random((60000, 2))
        r[r.sum(1) > 1] = 1 - r[r.sum(1) > 1]
        for q in T[k, 0] + r[:, :1] * (T[k, 1] - T[k, 0]) + r[:, 1:] * (T[k, 2] - T[k, 0]):
            if tree.ray_cast(Vector(q), Vector((0, 0, 1)))[0]:
                continue
            under = tree.ray_cast(Vector(q), Vector((0, 0, -1)))
            if under[0]:
                key = tuple(round(float(c), 1) for c in q)
                spots[key] = max(spots.get(key, 0), round(under[3], 3))
    return spots


def inside_blender(name):
    import bmesh
    import bpy

    sys.path[:0] = [KIT, os.path.join(ART, "build")]
    import dsart as ds

    spec = importlib.util.spec_from_file_location(name, os.path.join(ART, "build", name + ".py"))
    model = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(model)
    out = os.path.join(ART, "out", name, "fit")
    ds.reset()
    hat = ds.as_list(model.build(out))
    wearer = model.monkey(ds)
    for o in wearer:                             # only the head and shoulders, so the pictures are close
        o.data.transform(o.matrix_world)
        o.matrix_world.identity()
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, LOW), plane_no=(0, 0, 1), clear_inner=True)
        bm.to_mesh(o.data)
        bm.free()

    poke = pokes(hat, wearer)
    print(f"[fit] {name}: hair or cloth comes through the hat at {len(poke)} spots", sorted(poke.items(), key=lambda p: -p[1])[:8])
    if "--test" in sys.argv:
        return
    ds.previews(hat + wearer, out, prefix="on", res=(760, 640), views=VIEWS)


def main():
    from PIL import Image

    name = sys.argv[1]
    run = subprocess.run([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "-P", os.path.abspath(__file__), "--", name],
                         capture_output=True, text=True, encoding="utf-8", errors="replace")
    if run.returncode:
        sys.exit((run.stdout + run.stderr)[-3000:])
    print("\n".join(line for line in run.stdout.splitlines() if line.startswith("[fit]")))
    folder = os.path.join(ART, "out", name, "fit")
    sheet = Image.new("RGBA", (760 * len(VIEWS), 640), "white")
    for k, view in enumerate(VIEWS):
        sheet.alpha_composite(Image.open(os.path.join(folder, f"on_{view}.png")).convert("RGBA"), (760 * k, 0))
    sheet.convert("RGB").save(os.path.join(folder, "on_monkey.png"))


if __name__ == "__main__":
    if "--" in sys.argv:
        inside_blender(sys.argv[sys.argv.index("--") + 1])
    else:
        main()
