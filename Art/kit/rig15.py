"""Turns a finished character into a skinned R15 body: 15 meshes with Roblox's part names on one skeleton.

    blender -b --factory-startup -P Art/kit/rig15.py -- <Name> [--unbaked] [--poses[=walk,grab]]

Reads out/<Name>/<Name>.glb (the baked model, one mesh), or builds the model fresh with --unbaked to try the weights
before a bake. Writes out/<Name>/rig/<Name>_R15.glb and rig.json (joints, attachments and part centres in Roblox studs).
--poses renders the test poses. The build script supplies:

    RIG = {"joints": {part without Left/Right: (x, y, z)}, "arm_turn": degrees, "points": {...}, "root": {...}}
    rig_weights(co, shell, tris) -> (names, weights, owners)

Optional in RIG: "extra": {"Tail": {"parent": "LowerTorso", "bones": [("Tail1", (x, y, z)), ...]}} adds one more mesh on
a chain of its own bones, and "poses": {pose: {bone: degrees}} adds to the test poses. rig_weights then also gives
weights for those bones. "hand_turn": degrees turns the hands about the line of the arm in the rest pose (negative
brings the thumbs forward), and "smooth_first": True takes the sharp edges from the pose the model was built in, so an
armpit that closes in the rest pose does not get a hard line.

Everything is written for the +X half; +X in Blender is the character's left. Every joint has no rotation at rest, so
a clip made for one body plays on all of them.
"""
import importlib.util
import json
import math
import os
import sys

KIT = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(KIT)
sys.path.insert(0, KIT)

import bmesh  # noqa: E402
import bpy  # noqa: E402
import numpy as np  # noqa: E402

import dsart as ds  # noqa: E402

LIMBS = ("UpperArm", "LowerArm", "Hand", "UpperLeg", "LowerLeg", "Foot")
PARENT = {"LowerTorso": None, "UpperTorso": "LowerTorso", "Head": "UpperTorso"}
JOINT = {"LowerTorso": "Root", "UpperTorso": "Waist", "Head": "Neck"}
for _s in ("Left", "Right"):
    PARENT.update({_s + "UpperArm": "UpperTorso", _s + "LowerArm": _s + "UpperArm", _s + "Hand": _s + "LowerArm",
                   _s + "UpperLeg": "LowerTorso", _s + "LowerLeg": _s + "UpperLeg", _s + "Foot": _s + "LowerLeg"})
    JOINT.update({_s + "UpperArm": _s + "Shoulder", _s + "LowerArm": _s + "Elbow", _s + "Hand": _s + "Wrist",
                  _s + "UpperLeg": _s + "Hip", _s + "LowerLeg": _s + "Knee", _s + "Foot": _s + "Ankle"})
PARTS = list(PARENT)                              # parents always come before their children

# test poses: degrees about (x, y, z) in Blender axes; a negative x swings a limb forward, a positive x bends a knee
POSES = {
    "rest": {},
    "walk": {"LeftUpperArm": (-32, 0, 0), "RightUpperArm": (32, 0, 0), "LeftLowerArm": (-25, 0, 0),
             "RightLowerArm": (-15, 0, 0), "LeftUpperLeg": (28, 0, 0), "RightUpperLeg": (-34, 0, 0),
             "LeftLowerLeg": (38, 0, 0), "RightLowerLeg": (8, 0, 0), "LeftFoot": (-12, 0, 0),
             "UpperTorso": (-4, 0, 5), "Head": (4, 0, -5)},
    "grab": {"LeftUpperArm": (-85, 0, 0), "RightUpperArm": (-85, 0, 0), "LeftLowerArm": (-20, 0, 0),
             "RightLowerArm": (-20, 0, 0), "UpperTorso": (-12, 0, 0), "Head": (10, 0, 25)},
    "stress": {"LeftUpperArm": (0, -75, 0), "RightUpperArm": (-160, 0, 0), "LeftLowerArm": (-100, 0, 0),
               "RightLowerArm": (-70, 0, 0), "LeftHand": (0, 0, 40), "RightHand": (-40, 0, 0),
               "LeftUpperLeg": (-90, 0, 0), "RightUpperLeg": (20, 0, 0), "LeftLowerLeg": (95, 0, 0),
               "RightLowerLeg": (60, 0, 0), "RightFoot": (25, 0, 0), "UpperTorso": (-15, 0, 20), "Head": (-15, 0, 35)},
}


def add_extra(rig):
    """Adds the extra bones to the list of parts. Returns the mesh every bone's triangles go to."""
    mesh_of = {p: p for p in PARTS}
    for mesh, chain in rig.get("extra", {}).items():
        parent = chain["parent"]
        for bone, _ in chain["bones"]:
            PARTS.append(bone)
            PARENT[bone], mesh_of[bone], parent = parent, mesh, bone
    for pose, angles in rig.get("poses", {}).items():
        POSES.setdefault(pose, {}).update(angles)
    return mesh_of


def rot(deg):
    x, y, z = (math.radians(v) for v in deg)
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return rz @ ry @ rx


def pose_matrices(joints, pose):
    """World matrix of every part's bone, as an offset from rest."""
    out = {}
    for part in PARTS:
        j, m = np.array(joints[part]), np.eye(4)
        m[:3, :3] = rot(pose.get(part, (0, 0, 0)))
        m[:3, 3] = j - m[:3, :3] @ j
        out[part] = out[PARENT[part]] @ m if PARENT[part] else m
    return out


def deform(co, W, mats):
    v = np.c_[co, np.ones(len(co))]
    return sum(W[:, i:i + 1] * (v @ mats[p].T)[:, :3] for i, p in enumerate(PARTS))


def shells(n, tris):
    """The number of the connected piece each vertex belongs to."""
    label = np.arange(n)
    e = np.concatenate([tris[:, [0, 1]], tris[:, [1, 2]]])
    while True:
        low = np.minimum(label[e[:, 0]], label[e[:, 1]])
        new = label.copy()
        np.minimum.at(new, e[:, 0], low)
        np.minimum.at(new, e[:, 1], low)
        new = new[new]
        if (new == label).all():
            return np.unique(label, return_inverse=True)[1]
        label = new


def roblox(p):
    """Blender studs to the place where Roblox's importer puts them."""
    return [round(float(v), 4) for v in (-p[0], p[2], p[1])]


def load(name, model, out, unbaked):
    ds.reset()
    if unbaked:
        obj = ds.as_list(model.build(out))[0]
    else:
        bpy.ops.import_scene.gltf(filepath=os.path.join(out, f"{name}.glb"))
        obj = next(o for o in bpy.context.scene.objects if o.type == "MESH")
        obj.data.transform(obj.matrix_world)
        obj.matrix_world.identity()
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)      # the GLB splits vertices along UV seams
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.to_mesh(obj.data)
    bm.free()
    for a in ("custom_normal",):
        if a in obj.data.attributes:
            obj.data.attributes.remove(obj.data.attributes[a])
    return obj


def set_co(obj, co):
    obj.data.vertices.foreach_set("co", np.asarray(co, np.float32).ravel())
    obj.data.update()


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    name, unbaked = args[0], "--unbaked" in args
    spec = importlib.util.spec_from_file_location(name, os.path.join(ART, "build", f"{name}.py"))
    model = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(model)
    out = os.path.join(ART, "out", name)
    rig_dir = os.path.join(out, "rig")
    os.makedirs(rig_dir, exist_ok=True)

    mesh_of = add_extra(model.RIG)
    obj = load(name, model, out, unbaked)
    n = len(obj.data.vertices)
    co = np.empty(n * 3)
    obj.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    tris = np.array([p.vertices[:] for p in obj.data.polygons])
    shell = shells(n, tris)

    # weights for the +X half's names, then shared out to left and right
    names, w, owners = model.rig_weights(co, shell, tris)
    W, own = np.zeros((n, len(PARTS))), np.zeros((n, len(PARTS)))
    left = np.clip(co[:, 0] / 0.08 + 0.5, 0, 1)
    left = left * left * (3 - 2 * left)
    for i, part in enumerate(names):
        if part in LIMBS:
            for side_name, side in (("Left", left), ("Right", 1 - left)):
                W[:, PARTS.index(side_name + part)] = w[:, i] * side
                own[:, PARTS.index(side_name + part)] = owners[:, i]
        else:
            W[:, PARTS.index(part)], own[:, PARTS.index(part)] = w[:, i], owners[:, i]
    W[W < 0.004] = 0
    assert (W.sum(1) > 0.5).all(), "a vertex has no bone"
    assert (W > 0).sum(1).max() <= 4, "more than 4 bones on a vertex"
    W /= W.sum(1, keepdims=True)

    joints = {}
    for part, p in model.RIG["joints"].items():
        if part in LIMBS:
            joints["Left" + part], joints["Right" + part] = tuple(p), (-p[0], p[1], p[2])
        else:
            joints[part] = tuple(p)
    for chain in model.RIG.get("extra", {}).values():
        joints.update({bone: tuple(p) for bone, p in chain["bones"]})

    # turn the arms down and make that the rest pose
    turn = model.RIG.get("arm_turn", 0)
    down = pose_matrices(joints, {"LeftUpperArm": (0, turn, 0), "RightUpperArm": (0, -turn, 0)})
    if "hand_turn" in model.RIG:
        for side, s in (("Left", 1), ("Right", -1)):
            hand = np.array(joints[side + "Hand"])
            x, y, z = (hand - joints[side + "LowerArm"]) / np.linalg.norm(hand - joints[side + "LowerArm"])
            a = math.radians(model.RIG["hand_turn"] * s)
            K, m = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]), np.eye(4)
            m[:3, :3] += math.sin(a) * K + (1 - math.cos(a)) * K @ K
            m[:3, 3] = hand - m[:3, :3] @ hand
            down[side + "Hand"] = down[side + "Hand"] @ m
    if model.RIG.get("smooth_first"):
        ds.smooth(obj, 50)
    move = lambda p, part: (down[part] @ np.array([*p, 1]))[:3]
    co = deform(co, W, down)
    set_co(obj, co)
    joints = {part: tuple(move(p, PARENT[part] or part)) for part, p in joints.items()}
    if not model.RIG.get("smooth_first"):
        ds.smooth(obj, 50)

    wanted = next((a.split("=")[1].split(",") for a in args if a.startswith("--poses=")), None)
    if "--poses" in args or wanted:
        for pose, angles in POSES.items():
            if wanted and pose not in wanted:
                continue
            set_co(obj, deform(co, W, pose_matrices(joints, angles)))
            ds.previews(obj, os.path.join(rig_dir, "poses"), prefix=pose, res=(600, 750),
                        views={"front": (0.35, -1, 0.1), "side": (1, -0.12, 0.05), "back": (-0.5, 1, 0.15)})
        set_co(obj, co)

    # every triangle goes to the part that moves it most, among the parts its shell may belong to
    meshes = list(dict.fromkeys(mesh_of[p] for p in PARTS))
    score = np.zeros((len(tris), len(meshes)))
    for i, s in enumerate((W * own)[tris].sum(1).T):
        score[:, meshes.index(mesh_of[PARTS[i]])] += s
    part_of = score.argmax(1)
    assert (score.max(1) > 0).all(), "a triangle has no part"

    normals = np.empty(len(obj.data.loops) * 3, np.float32)
    obj.data.corner_normals.foreach_get("vector", normals)
    normals = normals.reshape(-1, 3, 3)
    uv = np.empty(len(obj.data.loops) * 2, np.float32)
    if obj.data.uv_layers:
        obj.data.uv_layers.active.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 3, 2)

    arm_data = bpy.data.armatures.new(name + "Rig")
    rig = bpy.data.objects.new(name + "Rig", arm_data)
    bpy.context.scene.collection.objects.link(rig)
    ds.activate(rig)
    bpy.ops.object.mode_set(mode="EDIT")

    def bone(bone_name, head, parent):               # pointing straight up, which is no rotation once in Roblox
        b = arm_data.edit_bones.new(bone_name)
        b.head, b.tail = head, (head[0], head[1], head[2] + 0.2)
        b.roll = 0
        b.parent = parent
        return b
    root = bone("Root", (0, 0, 0), None)
    node = bone("HumanoidRootNode", joints["LowerTorso"], root)
    bones = {}
    for part in PARTS:
        bones[part] = bone(part, joints[part], bones[PARENT[part]] if PARENT[part] else node)
    bpy.ops.object.mode_set(mode="OBJECT")

    report = {"name": name, "parts": {}, "joints": {}, "points": {}}
    for mesh, chain in model.RIG.get("extra", {}).items():
        report.setdefault("extra", {})[mesh] = {"parent": chain["parent"],
                                                "bones": {b: roblox(joints[b]) for b, _ in chain["bones"]}}
    pieces = []
    for i, part in enumerate(meshes):
        faces = np.where(part_of == i)[0]
        assert len(faces), f"{part} is empty"
        used, inv = np.unique(tris[faces], return_inverse=True)
        me = bpy.data.meshes.new(part + "_Geo")
        me.from_pydata(co[used].tolist(), [], inv.reshape(-1, 3).tolist())
        layer = me.uv_layers.new(name="UVMap")
        layer.data.foreach_set("uv", uv[faces].ravel())
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.normals_split_custom_set(normals[faces].reshape(-1, 3).tolist())       # shaded as the whole body, so no seams
        for m in obj.data.materials:
            me.materials.append(m)
        if unbaked:
            me.polygons.foreach_set("material_index", [obj.data.polygons[f].material_index for f in faces])
        piece = bpy.data.objects.new(part + "_Geo", me)
        bpy.context.scene.collection.objects.link(piece)
        for k in np.where(W[used].max(0) > 0)[0]:
            g = piece.vertex_groups.new(name=PARTS[k])
            for v in np.where(W[used, k] > 0)[0]:
                g.add([int(v)], float(W[used[v], k]), "REPLACE")
        piece.parent = rig
        piece.modifiers.new("Armature", "ARMATURE").object = rig
        pieces.append(piece)
        lo, hi = co[used].min(0), co[used].max(0)
        size = hi - lo
        report["parts"][part] = {"triangles": len(faces), "centre": roblox((lo + hi) / 2),
                                 "size": [round(float(v), 4) for v in (size[0], size[2], size[1])],
                                 "bones": [PARTS[k] for k in np.where(W[used].max(0) > 0)[0]]}
        if part in JOINT:
            report["joints"][JOINT[part]] = {"parent": PARENT[part] or "HumanoidRootPart", "part": part,
                                             "at": roblox(joints[part])}

    # named points, moved with the part they sit on
    for point, (part, p) in model.RIG["points"].items():
        both = [("Left", 1), ("Right", -1)] if part in LIMBS else [("", 1)]
        for side, s in both:
            q = move((p[0] * s, p[1], p[2]), side + part)
            report["points"][side + point] = {"part": side + part, "at": roblox(q)}
    lo, hi = co.min(0), co.max(0)
    report["size"] = [round(float(v), 4) for v in (hi - lo)[[0, 2, 1]]]
    report["feet"] = round(float(lo[2]), 4)
    report["root"] = model.RIG["root"]

    for o in bpy.context.view_layer.objects.selected:
        o.select_set(False)
    for o in pieces + [rig]:
        o.select_set(True)
    bpy.context.view_layer.objects.active = rig
    path = os.path.join(rig_dir, f"{name}_R15.glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True,
                              export_apply=True, export_skins=True, export_animations=False)
    with open(os.path.join(rig_dir, "rig.json"), "w") as f:
        json.dump(report, f, indent=1)
    for part, d in report["parts"].items():
        print(f"[rig15] {part}: {d['triangles']} triangles, {d['size']}, bones {d['bones']}")
    print(f"[rig15] {len(tris)} triangles, {report['size']} studs (x, y, z in Roblox), {path}")


try:
    main()
except Exception:
    import traceback

    traceback.print_exc()
    sys.exit(1)
