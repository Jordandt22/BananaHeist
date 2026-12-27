"""The finished monkey, bent as the game bends it: for checking what it wears. Used by shoe_fit.py and neck_fit.py, in Blender.

    m = posed.monkey()                      # 4 studs tall, from out/Monkey/Monkey.glb
    M = m.of("walkNew", 0.25)               # a 4x4 for each body part, at a quarter of the clip; also "stand" and "crouch"
    m.skin(M)                               # the points of the bent monkey
    posed.move(M["Head"], points)           # something stiff that moves with one part
"""
import importlib.util
import json
import os
import sys
import types

import numpy as np

KIT = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(KIT)
LEAN, KNEE, DROP = 50, 75, 1.14 * 0.645 / 1.2     # Game/src/client/Controllers/CrouchPoseController.luau, at 4 studs
CLIPS = ("walkNew", "runNew", "walkOld", "runOld")


def script(which):
    sys.path[:0] = [p for p in (KIT, os.path.join(ART, "build")) if p not in sys.path]
    spec = importlib.util.spec_from_file_location(which, os.path.join(ART, "build", which + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def move(m, V):
    return V @ m[:3, :3].T + m[:3, 3]


def monkey():
    """The rig, as in clipcheck.py, with the tail left hanging."""
    rig15 = types.ModuleType("rig15")                        # its functions, without running it
    rig15.__file__ = os.path.join(KIT, "rig15.py")
    source = open(rig15.__file__, encoding="utf-8").read()
    exec(compile(source.split("\ntry:\n    main()\n")[0], rig15.__file__, "exec"), rig15.__dict__)

    body = script("Monkey")
    obj = rig15.load("Monkey", body, os.path.join(ART, "out", "Monkey"), False)
    n = len(obj.data.vertices)
    co = np.empty(n * 3)
    obj.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    tris = np.array([p.vertices[:] for p in obj.data.polygons])
    shell = rig15.shells(n, tris)

    P = rig15.PARTS
    turn = np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0]], float)
    names, w, _ = body.rig_weights(co, shell, tris)
    W = np.zeros((n, len(P)))
    left = np.clip(co[:, 0] / 0.08 + 0.5, 0, 1)
    left = left * left * (3 - 2 * left)
    J = {}
    for i, p in enumerate(names):
        if p in rig15.LIMBS:
            W[:, P.index("Left" + p)] = w[:, i] * left
            W[:, P.index("Right" + p)] = w[:, i] * (1 - left)
        else:
            W[:, P.index(p if p in P else "LowerTorso")] += w[:, i]
    W /= W.sum(1, keepdims=True)
    for p, v in body.RIG["joints"].items():
        if p in rig15.LIMBS:
            J["Left" + p], J["Right" + p] = np.array(v, float), np.array((-v[0], v[1], v[2]), float)
        else:
            J[p] = np.array(v, float)

    def rot(d):
        x, y, z = np.radians(d)
        c, s = np.cos, np.sin
        R = np.array([[1, 0, 0], [0, c(x), -s(x)], [0, s(x), c(x)]]) @ np.array([[c(y), 0, s(y)], [0, 1, 0], [-s(y), 0, c(y)]]) \
            @ np.array([[c(z), -s(z), 0], [s(z), c(z), 0], [0, 0, 1]])
        return turn.T @ R @ turn

    def pose(at, drop=0.0):
        """Matrices for turns in degrees about Roblox's axes, for each part."""
        out = {}
        for p in P:
            if p not in J:
                out[p] = out[rig15.PARENT[p]] if rig15.PARENT.get(p) else np.eye(4)
                continue
            m = np.eye(4)
            m[:3, :3] = rot(at.get(p, (0, 0, 0)))
            m[:3, 3] = J[p] - m[:3, :3] @ J[p]
            out[p] = out[rig15.PARENT[p]] @ m if rig15.PARENT[p] else m
            if p == "LowerTorso":
                out[p][2, 3] -= drop
        return out
    clips = json.load(open(os.path.join(KIT, "clips.json")))
    down = {"LeftUpperArm": (0, 0, 0), "RightUpperArm": (0, 0, 0)}

    def of(clip, at):
        """Joint matrices for a moment of a clip (0..1 of its length)."""
        if clip == "stand":
            return pose(down)
        if clip == "crouch":
            turns = {"LowerTorso": (-LEAN, 0, 0), "Head": (40, 0, 0)}
            for s in ("Left", "Right"):
                turns.update({s + "UpperLeg": (LEAN + KNEE, 0, 0), s + "LowerLeg": (-2 * KNEE, 0, 0), s + "Foot": (KNEE, 0, 0)})
            return pose(turns, DROP)
        frames = list(clips["clips"][clip].values())
        return pose(dict(zip(clips["parts"], frames[round(at * (len(frames) - 1))])))

    return types.SimpleNamespace(
        obj=obj, co=co, tris=tris, shell=shell, parts=P, joints=J, W=W, dominant=W.argmax(1), pose=pose, of=of,
        frames=lambda clip: len(clips["clips"][clip]) if clip in clips["clips"] else 1,
        skin=lambda M: rig15.deform(co, W, M), show=lambda o, V: rig15.set_co(o, V))
