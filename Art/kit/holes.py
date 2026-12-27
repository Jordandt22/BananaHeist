"""Looks at a model from all sides and reports where the inside of a surface can be seen, which shows as a hole in Roblox.

    blender -b --factory-startup -P Art/kit/holes.py -- <Name> [--unbaked] [x y z size]

With a point and a size it looks only at that spot, much more finely. Open rims, such as those of eyes, always give a few.
"""
import sys, os, importlib.util, types, collections
ART = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ART + "/kit")
import numpy as np, bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; name = a[0]
R = types.ModuleType("rig15"); R.__file__ = ART + "/kit/rig15.py"
exec(compile(open(R.__file__, encoding="utf-8").read().split("\ntry:\n    main()\n")[0], R.__file__, "exec"), R.__dict__)
spec = importlib.util.spec_from_file_location(name, f"{ART}/build/{name}.py"); model = importlib.util.module_from_spec(spec); spec.loader.exec_module(model)
obj = R.load(name, model, f"{ART}/out/{name}", "--unbaked" in a)
co = np.array([v.co[:] for v in obj.data.vertices]); tris = [p.vertices[:] for p in obj.data.polygons]
tree = BVHTree.FromPolygons(co.tolist(), tris); lo, hi = co.min(0), co.max(0); mid = (lo + hi) / 2; wide = tall = float(max(hi - lo)) / 2 + 0.2
spot = [float(v) for v in a[1:] if not v.startswith('--')]
if spot: mid, wide, tall = np.array(spot[:3]), spot[3], spot[3]
step = max(wide / 85, 0.004)
seen, bad = 0, collections.Counter()
for el in (-10, 10, 35, 65):
    for az in range(0, 360, 30):
        e, z = np.radians(el), np.radians(az); d = np.array([np.cos(e) * np.sin(z), np.cos(e) * np.cos(z), np.sin(e)])      # towards the camera
        u = np.array([np.cos(z), -np.sin(z), 0]); w = np.cross(u, d); w = w if w[2] > 0 else -w
        for i in np.arange(-wide, wide, step):
            for j in np.arange(-tall, tall, step):
                hit = tree.ray_cast(Vector(mid + u * i + w * j + d * 8), Vector(-d))
                if hit[0] is None: continue
                seen += 1
                if hit[1].dot(Vector(d)) < -0.02: bad[tuple(round(float(q), 1) for q in hit[0])] += 1
print(f"[holes] {name}: {sum(bad.values())} of {seen} looks see an inside;", bad.most_common(14))
