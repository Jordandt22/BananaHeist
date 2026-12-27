"""What hangs on the monkey's neck, standing, in the game's own walk and run clips and in its crouch: pictures and checks.

    blender -b --factory-startup -P Art/kit/neck_fit.py -- BowTie [--baked] [--test]

The build script gives build(out), one or more meshes round out/Monkey/Monkey.glb. They are stiff and move with the upper body, as
in the game. Printed for each clip, in studs of the 4 stud monkey: how deep the piece goes into the head, how near the hands and
forearms come, and how much of what shows when standing sinks into the shoulders; and where the duffle's strap crosses it, whether
the strap comes out through it. The pictures go to out/<Name>/fit/on_monkey.png (put together by make_sheet with Pillow, from a
plain Python: py -3 Art/kit/neck_fit.py BowTie).
"""
import os
import sys

KIT = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(KIT)
VIEWS = {"front": (0.35, -1, 0.08), "side": (1, -0.25, 0.10), "back": (-0.5, 1, 0.40)}
SHOW = [("stand", None), ("walkNew", 0.0), ("walkNew", 0.25), ("walkNew", 0.5), ("walkNew", 0.75),
        ("runNew", 0.0), ("runNew", 0.25), ("runNew", 0.5), ("runNew", 0.75), ("crouch", None)]
SIZE = (330, 300)


def make_sheet(name):
    from PIL import Image, ImageDraw

    folder = os.path.join(ART, "out", name, "fit")
    sheet = Image.new("RGB", (SIZE[0] * len(SHOW), (SIZE[1] + 22) * len(VIEWS)), "white")
    draw = ImageDraw.Draw(sheet)
    for i, (clip, at) in enumerate(SHOW):
        for j, view in enumerate(VIEWS):
            tile = Image.open(os.path.join(folder, f"{i}_{view}.png")).convert("RGBA")
            flat = Image.new("RGBA", tile.size, "white")
            flat.alpha_composite(tile)
            sheet.paste(flat.convert("RGB"), (SIZE[0] * i, (SIZE[1] + 22) * j + 22))
            draw.text((SIZE[0] * i + 8, (SIZE[1] + 22) * j + 5), f"{clip} {'' if at is None else at}", fill=(40, 40, 40))
    path = os.path.join(folder, "on_monkey.png")
    sheet.save(path)
    print(path)


def inside_blender(name, baked, test):
    import bpy
    import numpy as np
    from mathutils import Matrix, Vector
    from mathutils.bvhtree import BVHTree

    sys.path[:0] = [KIT, os.path.join(ART, "build")]
    import dsart as ds
    import posed
    from posed import move

    m = posed.monkey()

    def load(path):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=path)
        new = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
        for o in new:
            o.data.transform(o.matrix_world)
            o.matrix_world.identity()
        return new
    piece = load(os.path.join(ART, "out", name, name + ".glb")) if baked else ds.as_list(posed.script(name).build(os.path.join(ART, "out", name)))
    points = lambda o: np.array([v.co[:] for v in o.data.vertices])
    rest = [points(o) for o in piece]
    V = np.vstack(rest)

    # ---- spots all over the piece, as dense everywhere
    corners = []
    for o, r in zip(piece, rest):
        o.data.calc_loop_triangles()
        corners.append(r[[t.vertices[:] for t in o.data.loop_triangles]])
    T = np.vstack(corners)
    rng = np.random.default_rng(3)
    normal = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    area = np.linalg.norm(normal, axis=1)
    k, r = rng.choice(len(T), 2500, p=area / area.sum()), rng.random((2500, 2))
    r[r.sum(1) > 1] = 1 - r[r.sum(1) > 1]
    spots = T[k, 0] + r[:, :1] * (T[k, 1] - T[k, 0]) + r[:, 1:] * (T[k, 2] - T[k, 0])
    facing = normal[k] / area[k][:, None]

    # ---- the monkey in pieces: the head's shells, and the body's by the part that moves them most
    of_head = [s for s in np.unique(m.shell) if (m.dominant[m.shell == s] == m.parts.index("Head")).mean() > 0.9]
    trunk = np.bincount(m.shell[m.dominant == m.parts.index("UpperTorso")]).argmax()

    def tree(now, keep):
        index = np.full(len(now), -1)
        index[keep] = range(keep.sum())
        return BVHTree.FromPolygons(now[keep].tolist(), [t for t in index[m.tris].tolist() if min(t) >= 0])

    def depth(t, q):
        """How deep q is inside the closed shell t; under 0: outside, that far away."""
        at, n, _, far = t.find_nearest(Vector(q))
        return far if (Vector(q) - at).dot(n) < 0 else -far
    still = tree(m.skin(m.of("stand", None)), m.shell == trunk)
    shown = np.array([depth(still, q) < 0 for q in move(m.of("stand", None)["UpperTorso"], spots)])
    outer = shown & ((facing * np.c_[spots[:, :2], np.zeros(len(spots))]).sum(1) > 0.1)     # looks away from the neck
    print(f"[fit] standing: {shown.mean():.0%} of the piece is outside the body; {outer.sum()} spots of {len(spots)} look outward")
    hands = [m.parts.index(s + p) for s in ("Left", "Right") for p in ("Hand", "LowerArm")]
    for clip in ("stand", *posed.CLIPS, "crouch"):
        count = m.frames(clip)
        head, sunk, near = [], [], []
        for f in range(count):
            M = m.of(clip, f / max(1, count - 1))
            now, Q = m.skin(M), move(M["UpperTorso"], spots)
            into = np.zeros(len(Q))
            for s in of_head:
                t = tree(now, m.shell == s)
                into = np.maximum(into, [depth(t, q) for q in Q])
            i = int(into.argmax())
            head.append((round(float(into[i]), 3), tuple(spots[i].round(2).tolist()), int((into[outer] > 0.01).sum())))
            body = tree(now, m.shell == trunk)
            sunk.append(float(np.mean([depth(body, q) > 0 for q in Q[outer]])))
            arms = now[np.isin(m.dominant, hands)]
            near.append(min(float(np.linalg.norm(arms - q, axis=1).min()) for q in Q[outer][::4]))
        worst = max(head, key=lambda h: h[0])
        print(f"[fit] {clip}: into the head by {worst[0]} at {worst[1]}, {max(h[2] for h in head)} outward spots hidden in it; "
              f"sunk into the shoulders {min(sunk):.0%} to {max(sunk):.0%} of the outside; hands and forearms {min(near):.3f} away")

    # ---- the duffle's strap, on the chest and the shoulder
    bag = load(os.path.join(ART, "out", "LootBag", "LootBag.glb"))
    high = np.concatenate([points(o)[:, 2] for o in bag if o.name.startswith("LootBag")])
    place = Matrix.Scale(1 / 1.2, 4) @ posed.script("LootBag").worn((high.min() + high.max()) / 2)
    for o in bag:
        o.data.transform(place)
    strap = next(o for o in bag if o.name.startswith("Strap"))
    own = BVHTree.FromPolygons(V.tolist(), sum(([[i + sum(map(len, rest[:n])) for i in p.vertices] for p in o.data.polygons] for n, o in enumerate(piece)), []))
    through = []
    for v in strap.data.vertices:                            # the piece lies further in here: the strap runs outside it
        away = Vector((v.co.x, v.co.y, 0)).normalized()
        back = own.ray_cast(v.co, -away)
        if own.ray_cast(v.co, away)[0] is None and back[0] is not None and Vector((back[0].x, back[0].y, 0)).dot(away) > 0:
            through.append((round(back[3], 3), tuple(round(c, 2) for c in v.co)))
    print(f"[fit] strap outside the piece at {len(through)} of {len(strap.data.vertices)} points, at most", sorted(through)[-3:])
    if test:
        return

    # ---- pictures
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 12
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = "Standard"
    scene.render.film_transparent = True
    scene.render.resolution_x, scene.render.resolution_y = SIZE
    scene.render.image_settings.file_format, scene.render.image_settings.color_mode = "PNG", "RGBA"
    ds._world("#ffffff", 0.75)
    ds._light("Key", "AREA", Vector((-4, -6, 6)), Vector((0, 0, 2)), 260, "#fff4e8", size=6)
    data = bpy.data.cameras.new("Cam")
    data.type, data.ortho_scale = "ORTHO", 2.5
    camera = bpy.data.objects.new("Cam", data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    folder = os.path.join(ART, "out", name, "fit")
    os.makedirs(folder, exist_ok=True)
    carried = [(o, points(o)) for o in bag]
    for i, (clip, at) in enumerate(SHOW):
        M = m.of(clip, at)
        m.show(m.obj, m.skin(M))
        for o, r in [*zip(piece, rest), *carried]:
            m.show(o, move(M["UpperTorso"], r))
        middle = Vector(move(M["UpperTorso"], np.array([[0, -0.15, 2.05]]))[0])
        for o in bag:
            o.hide_render = i % 2 == 0                       # with the bag in every other picture
        for view, direction in VIEWS.items():
            d = Vector(direction).normalized()
            camera.location = middle + d * 10
            camera.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
            scene.render.filepath = os.path.join(folder, f"{i}_{view}.png")
            bpy.ops.render.render(write_still=True)


if "--" in sys.argv:
    try:
        args = sys.argv[sys.argv.index("--") + 1:]
        inside_blender(args[0], "--baked" in args, "--test" in args)
    except Exception:
        import traceback

        traceback.print_exc()
        sys.exit(1)
elif __name__ == "__main__":
    make_sheet(sys.argv[1])
