"""A held item in the monkey's right hand, with the arm raised 90 degrees as Roblox's tool pose does. Renders only.

    blender -b --factory-startup -P Art/kit/in_hand.py -- BananaGun

The item's build script must point its front to -Y and give POINTS["Grip"]: the spot that sits on the monkey's
RightGripAttachment. Pictures go to Art/out/<Name>/hand/.
"""
import importlib.util
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

KIT = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(KIT)
sys.path[:0] = [KIT, os.path.join(ART, "build")]
import dsart as ds  # noqa: E402

name = sys.argv[sys.argv.index("--") + 1]
spec = importlib.util.spec_from_file_location(name, os.path.join(ART, "build", f"{name}.py"))
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
out = os.path.join(ART, "out", name, "hand")
os.makedirs(out, exist_ok=True)

ds.reset()
item = ds.as_list(module.build(out))
bpy.ops.import_scene.gltf(filepath=os.path.join(ART, "out", "Monkey", "rig", "Monkey_R15.glb"))
arm = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
body = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.find_armature() is arm]
rig = json.load(open(os.path.join(ART, "out", "Monkey", "rig", "rig.json"), encoding="utf-8"))
blender = lambda p: Vector((-p[0], p[2], p[1]))                 # Roblox studs to Blender's
shoulder, grip = blender(rig["joints"]["RightShoulder"]["at"]), blender(rig["points"]["RightGripAttachment"]["at"])
turn = Matrix.Translation(shoulder) @ Matrix.Rotation(math.radians(-90), 4, "X") @ Matrix.Translation(-shoulder)
bone, world = arm.pose.bones["RightUpperArm"], arm.matrix_world
bone.matrix = world.inverted() @ turn @ world @ bone.matrix
for o in item:
    o.matrix_world = Matrix.Translation(turn @ grip - Vector(module.POINTS["Grip"])) @ o.matrix_world
bpy.context.view_layer.update()

graph, still = bpy.context.evaluated_depsgraph_get(), []
for o in body:                                   # frozen copies: the kit frames its pictures by the mesh as it is
    mesh = bpy.data.meshes.new_from_object(o.evaluated_get(graph))
    mesh.transform(o.matrix_world)
    copy = bpy.data.objects.new(o.name + "_posed", mesh)
    bpy.context.scene.collection.objects.link(copy)
    still.append(copy)
    o.hide_render = True
ds.previews(still + item, out, prefix="all", res=(800, 900), views={"out": (-1, -0.35, 0.1), "front": (0.5, -1, 0.1), "player": (-0.45, 1, 0.3)})
near = [c for c in still if "RightHand" in c.name or "RightLowerArm" in c.name]
for c in still:
    c.hide_render = c not in near
ds.previews(near + item, out, prefix="near", res=(800, 640), views={"out": (-1, -0.15, 0.1), "in": (1, -0.4, 0.15)})
