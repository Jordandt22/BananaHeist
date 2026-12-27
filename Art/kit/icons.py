"""Item icons from the finished models: one camera, one set of lights, one outline for all of them.

    py -3 Art/kit/icons.py                  # every item in ITEMS
    py -3 Art/kit/icons.py Drill LootBag    # only these
    py -3 Art/kit/icons.py Drill --draft    # quick and a little grainy, to try an angle or a colour

Reads Art/out/<Model>/<Model>.glb (the baked model that is in the game) and writes Art/out/Icons/<Item>.png:
512 x 512, see-through, the item and its outline filling FILL of the square. Renders only, nothing is uploaded.
A new item needs one line in ITEMS. Runs Blender: check first that no other session is using it.
"""
import math
import os
import subprocess
import sys
import tempfile

KIT = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(KIT)
OUT = os.path.join(ART, "out", "Icons")
RAW = os.path.join(tempfile.gettempdir(), "bananaheist_icons")      # the unfinished renders
BLENDER = os.environ.get("BLENDER", r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")

SIZE = 512          # finished picture
RENDER = 1024       # rendered at twice the size, then shrunk
FILL = 0.94         # of the square, outline included
OUTLINE = 13        # pixels at SIZE: about 1 pixel at the toolbar's 34
OUTLINE_COLOUR = (255, 246, 222)
CAMERA = (-0.50, -1.0, 0.42)      # direction from the item to the camera

# model: the build's name. parts: only these meshes of it. turn: degrees about x, y, z before the picture is
# taken, so that the item's best side faces the camera and its front points right. roll: degrees in the picture,
# anticlockwise. gain: colour correction (linear r, g, b), where the paint was made for the game's light.
# lift: extra light on nearly black items, which would vanish on the dark slots; below 1 for items that come out too pale.
ITEMS = {
    "BananaGun": {"model": "BananaGun", "turn": (0, 0, 40), "roll": 9, "gain": (1.0, 1.22, 0.75)},
    "BananaPeel": {"model": "BananaPeel", "turn": (0, 0, 0), "gain": (0.95, 0.86, 0.5)},
    "Keycard": {"model": "CardReader", "parts": ("Keycard",), "turn": (0, 0, 180), "roll": 5},
    "Drill": {"model": "Drill", "turn": (0, 0, 40), "roll": 9},
    "GuardBaton": {"model": "GuardBaton", "turn": (0, 0, 50), "roll": -45, "lift": 1.5},
    "GuardGun": {"model": "GuardGun", "turn": (0, 0, 40), "roll": 9, "lift": 1.0},
    "LootBag": {"model": "LootBag", "turn": (24, 0, 26), "roll": -14, "lift": 2.0},
    # turned well towards the camera and rolled steeply, or it would be a thin line in a small slot
    "BananaBazooka": {"model": "BananaBazooka", "turn": (0, 0, 25), "roll": 57, "gain": (1.0, 0.93, 0.72)},
    "Fedora": {"model": "Fedora", "turn": (0, 0, 45), "roll": -7, "lift": 0.45},
    "TopHat": {"model": "TopHat", "turn": (0, 0, 40), "roll": -8, "lift": 0.85},
    # nearly from the front, or the propeller is seen end-on
    "PropellerCap": {"model": "PropellerCap", "turn": (0, 0, 8), "roll": -6, "lift": 0.65},
    "Sunglasses": {"model": "Sunglasses", "turn": (-20, 0, -14), "roll": 8, "lift": 1.2},
    "Boots": {"model": "Boots", "turn": (0, 0, 37), "roll": 0, "lift": 0.55},
    # straight from the front, or the open space inside the curls closes
    "FakeMoustache": {"model": "FakeMoustache", "turn": (-20, 0, -27), "roll": 7, "lift": 0.9},
    "Sneakers": {"model": "Sneakers", "turn": (6, 0, 36), "roll": -2, "lift": 0.47},
    # seen from a little above, so that the loop of the chain is open
    "GoldChain": {"model": "GoldChain", "turn": (0, 0, -27), "roll": 0, "lift": 0.68},
    "BowTie": {"model": "BowTie", "turn": (-20, 0, -27), "roll": 7, "lift": 0.6},
}


# ---------------------------------------------------------------- inside Blender

def render(names, draft):
    import bpy
    from mathutils import Euler, Matrix, Vector

    sys.path.insert(0, KIT)
    import dsart as ds

    for name in names:
        item = ITEMS[name]
        scene = ds.reset()
        bpy.ops.import_scene.gltf(filepath=os.path.join(ART, "out", item["model"], item["model"] + ".glb"))
        meshes = [o for o in scene.objects if o.type == "MESH"]
        if "parts" in item:
            for o in [o for o in meshes if o.name.split(".")[0] not in item["parts"]]:
                meshes.remove(o)
                o.hide_render = True
            assert len(meshes) == len(item["parts"]), [o.name for o in scene.objects]
        turn = Euler([math.radians(a) for a in item.get("turn", (0, 0, 0))]).to_matrix().to_4x4()
        for o in meshes:
            world = turn @ o.matrix_world
            o.parent = None
            o.matrix_world = world
        bpy.context.view_layer.update()
        for material in {m for o in meshes for m in o.data.materials if m}:
            _paint(material, item.get("gain", (1, 1, 1)), item.get("lift", 1.0))

        # the camera looks along CAMERA; roll turns the picture, not the light
        to_camera = Vector(CAMERA).normalized()
        look = (-to_camera).to_track_quat("-Z", "Y").to_matrix()
        look = look @ Matrix.Rotation(math.radians(-item.get("roll", 0)), 3, "Z")
        right, up = look.col[0], look.col[1]
        points = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
        xs, ys = [p.dot(right) for p in points], [p.dot(up) for p in points]
        depth = [p.dot(to_camera) for p in points]
        span = max(max(xs) - min(xs), max(ys) - min(ys))
        room = FILL - 2 * OUTLINE / SIZE
        middle = (right * (max(xs) + min(xs)) + up * (max(ys) + min(ys)) + to_camera * (max(depth) + min(depth))) / 2
        data = bpy.data.cameras.new("Icon")
        data.type = "ORTHO"
        data.ortho_scale = span / room
        data.clip_end = 100
        camera = bpy.data.objects.new("Icon", data)
        scene.collection.objects.link(camera)
        camera.matrix_world = Matrix.Translation(middle + to_camera * 30) @ look.to_4x4()
        scene.camera = camera

        # lights hang on the unrolled camera, scaled to the item: the same picture for a card and a baton
        side = to_camera.cross(Vector((0, 0, 1))).normalized() * -1      # to the right in the picture
        top = side.cross(to_camera).normalized() * -1
        if top.z < 0:
            top = -top
        for label, spot, energy, colour, size in (
                ("Key", (-0.9, 1.5, 1.7), 95, "#fff6ea", 1.6),
                ("Fill", (1.8, 0.1, 1.4), 28, "#eaf2ff", 2.4),
                ("RimLeft", (-1.6, 0.9, -1.5), 90, "#ffffff", 1.2),
                ("RimRight", (1.5, 1.2, -1.5), 110, "#ffffff", 1.2)):
            at = middle + (side * spot[0] + top * spot[1] + to_camera * spot[2]) * span
            ds._light(label, "AREA", at, middle, energy * span * span, colour, size=size * span)
        ds._world("#ffffff", 0.62)

        scene.cycles.samples = 24 if draft else 128
        scene.cycles.use_denoising = True
        scene.view_settings.view_transform = "Standard"
        scene.render.film_transparent = True
        scene.render.resolution_x = scene.render.resolution_y = SIZE if draft else RENDER
        scene.render.image_settings.file_format = "PNG"
        scene.render.image_settings.color_mode = "RGBA"
        scene.render.filepath = os.path.join(RAW, name + ".png")
        bpy.ops.render.render(write_still=True)
        print(f"[icons] {name}: {span:.2f} studs across")


def _paint(material, gain, lift):
    """Multiplies the baked colour by gain and lift."""
    tree = material.node_tree
    shader = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    socket = shader.inputs["Base Color"]
    if not socket.is_linked:
        return
    source = socket.links[0].from_socket
    node = tree.nodes.new("ShaderNodeVectorMath")
    node.operation = "MULTIPLY"
    node.inputs[1].default_value = [g * lift for g in gain]
    tree.links.new(source, node.inputs[0])
    tree.links.new(node.outputs[0], socket)


# ---------------------------------------------------------------- outside Blender

def finish(name):
    """Outline, shrink, and colour under the see-through edge so that it does not darken when shrunk again."""
    import numpy as np
    from PIL import Image
    from scipy import ndimage

    raw = np.asarray(Image.open(os.path.join(RAW, name + ".png")).convert("RGBA")).astype(np.float32) / 255
    colour, alpha = raw[..., :3], raw[..., 3]
    scale = raw.shape[0] / SIZE
    # distance to the item, smoothed a little so the outline has round corners and no steps
    away, nearest = ndimage.distance_transform_edt(alpha < 0.5, return_indices=True)
    away = ndimage.gaussian_filter(away, scale)
    # only around the outside: a trigger guard or a handle stays an open hole
    labels, _ = ndimage.label(alpha < 0.5)
    outside = ndimage.binary_dilation(labels == labels[0, 0], iterations=int(3 * scale))
    ring = np.clip(OUTLINE * scale - away + 0.5, 0, 1) * outside
    ink = np.array(OUTLINE_COLOUR, np.float32) / 255
    whole = alpha + ring * (1 - alpha)
    behind = np.where(outside[..., None], ink, colour[nearest[0], nearest[1]])
    mixed = np.where(outside[..., None], colour * alpha[..., None] + ink * (1 - alpha[..., None]),
                     np.where(alpha[..., None] > 0.5, colour, behind))
    small = lambda a: np.asarray(Image.fromarray(np.round(a * 255).astype(np.uint8)).resize((SIZE, SIZE), Image.LANCZOS))
    picture = np.dstack([small(mixed), small(whole)])
    path = os.path.join(OUT, name + ".png")
    Image.fromarray(picture, "RGBA").save(path)
    box = Image.fromarray(picture[..., 3]).point(lambda v: 255 if v > 8 else 0).getbbox()
    print(f"[icons] {name}: {path}, box {box}")
    assert box[0] > 0 and box[1] > 0 and box[2] < SIZE and box[3] < SIZE, "touches the edge of the picture"


def main():
    flags = [a for a in sys.argv[1:] if a == "--draft"]
    names = [a for a in sys.argv[1:] if a not in flags] or list(ITEMS)
    unknown = [n for n in names if n not in ITEMS]
    if unknown:
        sys.exit(f"not in ITEMS: {unknown}")
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(RAW, exist_ok=True)
    result = subprocess.run([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "-P", os.path.abspath(__file__),
                             "--", *names, *flags], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode != 0:
        sys.exit((result.stdout + result.stderr)[-3000:])
    print("\n".join(line for line in result.stdout.splitlines() if line.startswith("[icons]")))
    for name in names:
        finish(name)


if __name__ == "__main__":
    if "--" in sys.argv:
        given = sys.argv[sys.argv.index("--") + 1:]
        render([a for a in given if a != "--draft"], "--draft" in given)
    else:
        main()
