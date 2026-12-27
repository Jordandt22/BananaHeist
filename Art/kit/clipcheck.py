"""How far shoes and legs come out through a stiff coat or skirt, and hands go into it, in every frame of the game's clips.

    blender -b --factory-startup -P Art/kit/clipcheck.py -- <Name> [top]

Reads the baked out/<Name>/<Name>.glb and the RIG and rig_weights of the build script. The coat is the biggest piece that
ends below `top` (studs, default 2.6). For each clip and body part it prints: deepest (studs), at which second, frames
deeper than 0.03, frames in all. clips.json holds the joint angles of Roblox's walk and run clips: walkOld 507777826 and
runOld 507767714 (models with WideArms), walkNew 913402848 and runNew 913376220 (all others), in degrees, Roblox's axes.
"""
import sys, os, json, math, itertools, importlib.util
ART = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ART + "/kit")
import numpy as np, bpy
import types
rig15 = types.ModuleType("rig15"); rig15.__file__ = ART + "/kit/rig15.py"
_src = open(rig15.__file__, encoding="utf-8").read(); assert _src.count("\ntry:\n    main()\n") == 1
exec(compile(_src.split("\ntry:\n    main()\n")[0], rig15.__file__, "exec"), rig15.__dict__)      # its functions, without running it
from mathutils.bvhtree import BVHTree
from mathutils import Vector
args = sys.argv[sys.argv.index("--") + 1:]; name, TOP = args[0], float(args[1]) if len(args) > 1 else 2.6
D = json.load(open(ART + "/kit/clips.json"))
spec = importlib.util.spec_from_file_location(name, f"{ART}/build/{name}.py"); model = importlib.util.module_from_spec(spec); spec.loader.exec_module(model)
obj = rig15.load(name, model, f"{ART}/out/{name}", False)
n = len(obj.data.vertices); co = np.empty(n * 3); obj.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
tris = np.array([p.vertices[:] for p in obj.data.polygons]); shell = rig15.shells(n, tris)
P = rig15.PARTS; M = np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0]], float)
def rot(d):
    x, y, z = np.radians(d); c, s = np.cos, np.sin
    R = np.array([[1, 0, 0], [0, c(x), -s(x)], [0, s(x), c(x)]]) @ np.array([[c(y), 0, s(y)], [0, 1, 0], [-s(y), 0, c(y)]]) @ np.array([[c(z), -s(z), 0], [s(z), c(z), 0], [0, 0, 1]])
    return M.T @ R @ M
def mats(J, frame):
    out = {}
    at = dict(zip(D["parts"], frame))
    for p in P:
        m, j = np.eye(4), np.array(J[p]); m[:3, :3] = rot(at.get(p, (0, 0, 0))); m[:3, 3] = j - m[:3, :3] @ j
        out[p] = out[rig15.PARENT[p]] @ m if rig15.PARENT[p] else m
    return out
def setup(rig):
    names, w, _ = model.rig_weights(co, shell, tris); W = np.zeros((n, len(P)))
    left = np.clip(co[:, 0] / .08 + .5, 0, 1); left = left * left * (3 - 2 * left); J = {}
    for i, p in enumerate(names):
        if p in rig15.LIMBS:
            W[:, P.index("Left" + p)] = w[:, i] * left; W[:, P.index("Right" + p)] = w[:, i] * (1 - left)
        else: W[:, P.index(p)] = w[:, i]
    W /= W.sum(1, keepdims=True)
    for p, v in rig["joints"].items():
        if p in rig15.LIMBS: J["Left" + p], J["Right" + p] = tuple(v), (-v[0], v[1], v[2])
        else: J[p] = tuple(v)
    t = rig["arm_turn"]; down = rig15.pose_matrices(J, {"LeftUpperArm": (0, t, 0), "RightUpperArm": (0, -t, 0)})
    base = rig15.deform(co, W, down)
    return W, base, {p: tuple((down[rig15.PARENT[p] or p] @ np.array([*v, 1]))[:3]) for p, v in J.items()}
W0, base, J0 = setup(model.RIG)
dom = W0.argmax(1); isp = lambda *q: np.isin(dom, [P.index(x) for x in q])
coat_shell = max((s for s in range(shell.max() + 1)), key=lambda s: np.ptp(co[shell == s], 0).prod() if co[shell == s][:, 2].max() < TOP else 0)
coat_t = tris[shell[tris[:, 0]] == coat_shell]
print("coat", co[shell == coat_shell].min(0).round(2), co[shell == coat_shell].max(0).round(2))
HEM = co[shell == coat_shell][:, 2].min()
legs = {"shoe": np.where(isp("LeftFoot", "RightFoot") & np.isin(shell, [s for s in range(shell.max() + 1) if co[shell == s][:, 2].min() < .1 and co[shell == s][:, 2].max() < .62]))[0]}
legs["leg"] = np.where(isp("LeftUpperLeg", "RightUpperLeg", "LeftLowerLeg", "RightLowerLeg", "LeftFoot", "RightFoot") & ~np.isin(np.arange(n), legs["shoe"]))[0]
legs["shoe"], legs["leg"] = legs["shoe"][::4], legs["leg"][::2]
hands = np.where(isp("LeftHand", "RightHand"))[0][::4]
def outside(tree, pts, want_inside=False):
    worst, where = 0, None
    for p in pts:
        if p[2] < HEM + .02 or p[2] > 2.3: continue
        d = np.array([p[0], p[1] - .02, 0]); r = np.linalg.norm(d)
        if r < .15: continue
        d /= r; hit = tree.ray_cast(Vector((d[0] * 6, d[1] * 6 + .02, p[2])), Vector(-d), 6)[0]
        if hit is None: continue
        depth = (r - np.hypot(hit[0], hit[1] - .02)) * (-1 if want_inside else 1)
        if depth > worst: worst, where = depth, p
    return worst, where
def test(rig, full=False):
    W, b, J = setup(rig) if full else (W0, base, None)
    if J is None: J = {**J0, **{s + p: (v[0] * (1 if s == "Left" else -1), v[1], v[2]) for p, v in rig["joints"].items() if "Leg" in p or p == "Foot" for s in ("Left", "Right")}}
    res = {}
    for clip, frames in D["clips"].items():
        per = {"shoe": [], "leg": [], "hand": []}
        for t, f in sorted(frames.items()):
            m = mats(J, f); A = np.stack([m[p] for p in P])
            def at(ix): v = np.c_[b[ix], np.ones(len(ix))]; return np.einsum("vp,pij,vj->vi", W[ix], A, v)[:, :3]
            tree = BASE if not full else BVHTree.FromPolygons(at(np.arange(n)).tolist(), coat_t.tolist())
            per["shoe"].append((outside(tree, at(legs["shoe"]))[0], t))
            if full: per["leg"].append((outside(tree, at(legs["leg"]))[0], t)); per["hand"].append((outside(tree, at(hands), True)[0], t))
        res[clip] = {k: (round(float(max(v)[0]), 3), max(v)[1], int(sum(x[0] > .03 for x in v)), len(v)) for k, v in per.items() if v}
    return res
BASE = BVHTree.FromPolygons(base.tolist(), coat_t.tolist())
if __name__ == "__main__":
    for clip, r in test(model.RIG, True).items(): print("[clipcheck]", clip, r)
