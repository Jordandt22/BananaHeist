"""Shows the vault door in its frame and tests its swing: shut, half open and folded back.

    blender -b --factory-startup -P Art/kit/vault_scene.py -- [--test]

--test only checks for collisions, every 3 degrees. Pictures go to Art/out/VaultDoor/preview/scene_*.png.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

KIT = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(KIT)
sys.path[:0] = [KIT, os.path.join(ART, "build")]
import dsart as ds
import VaultDoor
import VaultFrame

bpy.ops.wm.read_factory_settings(use_empty=True)
out = os.path.join(ART, "out", "VaultDoor", "preview")
frame = VaultFrame.build(out)
door = VaultDoor.build(out)
K = VaultDoor.SCALE
FLOOR = VaultFrame.FLOOR * K
pin = Vector((*VaultDoor.PIN, 0)) * K


def report(o):
    """Counts what would show as a fault in the game."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(o.data)
    flat = sum(f.calc_area() < 1e-6 for f in bm.faces)
    wound = sum(len(e.link_loops) == 2 and e.link_loops[0].vert == e.link_loops[1].vert for e in bm.edges)
    print(f"[scene] {o.name}: {ds.tris(o)} triangles, {flat} zero-area faces, {wound} edges with a flipped face, "
          f"{sum(e.is_boundary for e in bm.edges)} open edges, {sum(len(e.link_faces) > 2 for e in bm.edges)} edges with 3+ faces")
    bm.free()


report(frame)
report(door)


def swing(degrees):
    """0 is shut, 180 folded back into the vault (+Y)."""
    door.matrix_world = Matrix.Translation(pin) @ Matrix.Rotation(math.radians(-degrees), 4, "Z") @ Matrix.Translation(-pin)
    bpy.context.view_layer.update()


def tree(o):
    return BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])


fixed, worst = tree(frame), 0
for a in range(0, 181, 3):
    swing(a)
    moving = tree(door)
    hits = moving.overlap(fixed)
    pts = [door.matrix_world @ v.co for v in door.data.vertices]
    low, back = min(p.z for p in pts) - FLOOR, min(p.y for p in pts)
    if hits:
        spots = [sum((door.matrix_world @ door.data.vertices[v].co for v in door.data.polygons[h[0]].vertices), Vector()) / len(door.data.polygons[h[0]].vertices) for h in hits]
        print(f"[scene] {a} degrees: {len(hits)} touching faces, near", [round(c, 2) for c in spots[0]], [round(c, 2) for c in spots[-1]])
        worst = max(worst, len(hits))
    if a in (0, 90, 180):
        gap = min(fixed.find_nearest(p)[3] for p in pts)
        print(f"[scene] {a} degrees: {low:.2f} above the floor, reaches y {back:.2f} to {max(p.y for p in pts):.2f}, x {min(p.x for p in pts):.2f} to {max(p.x for p in pts):.2f}, closest to the frame {gap:.3f}")
print("[scene] swing", "is clear" if not worst else f"HITS the frame ({worst} faces)")

if "--test" not in sys.argv:
    def flat(name, color, rough=0.6):
        return ds.Graph(name).finish(color, rough)

    def wall_and_floor():
        wall, floor = flat("Wall", "#0f6b45"), flat("Floor", "#cfc7bd")
        n, rows = 64, []
        ring = [(6.0 * K * math.cos(2 * math.pi * i / n), 6.0 * K * math.sin(2 * math.pi * i / n)) for i in range(n)]
        def edge(x, z):
            k = min(26.0 / max(abs(x), 1e-6), (16 + FLOOR if z > 0 else -FLOOR) / max(abs(z), 1e-6))
            return x * k, z * k
        for y, pts in ((-0.62, [edge(*p) for p in ring]), (-0.62, ring), (-1.62, ring), (-1.62, [edge(*p) for p in ring])):
            rows.append([Vector((x, y, z)) for x, z in pts])
        w = ds.loft("Wall", rows, [0] * 3, start=None, end=None)
        ds.set_materials(w, [wall])
        bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, FLOOR))
        ds.set_materials(bpy.context.object, [floor])

    wall_and_floor()
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    ds_setup = getattr(ds, "use_gpu", None)
    if ds_setup:
        ds_setup()
    scene.cycles.samples, scene.cycles.use_denoising = 32, True
    scene.view_settings.view_transform = "Standard"
    scene.render.resolution_x, scene.render.resolution_y = 900, 640
    ds._world("#ffffff", 0.8)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    scene.collection.objects.link(cam)
    scene.camera, cam.data.lens = cam, 32
    light = None
    for name, angle, eye, look in (("shut", 0, (-8, -23, 1.5), (0.5, 0, 0)), ("half", 75, (-11, 21, 4), (3, 2, -0.8)),
                                   ("open", 180, (-2, 26, 5), (5.4, 0, -0.4))):
        swing(angle)
        if light:
            bpy.data.objects.remove(light)
        eye, look = Vector(eye), Vector(look)
        light = ds._light("Key", "AREA", eye + Vector((0, 0, 7)), look, 1300, "#fff4e8", size=9)
        cam.location = eye
        cam.rotation_euler = (look - eye).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(out, f"scene_{name}.png")
        bpy.ops.render.render(write_still=True)
