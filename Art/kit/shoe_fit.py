"""Shoes on the monkey, standing, in the game's own walk and run clips and in its crouch: pictures and checks. Renders only.

    blender -b --factory-startup -P Art/kit/shoe_fit.py -- Boots [--baked] [--test]

The build script gives build(out), with the parts LeftFoot and RightFoot round out/Monkey/Monkey.glb. A shoe is stiff and
moves with the foot, as in the game. Printed: bare foot seen past the shoe, how near the shoes come to each other, and how
far a leg comes out through a shoe below its rim. The pictures go to out/<Name>/fit/on_monkey.png (put together by
make_sheet with Pillow, from a plain Python: py -3 Art/kit/shoe_fit.py Boots).
"""
import math
import os
import sys

KIT = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(KIT)
VIEWS = {"front": (0.45, -1, 0.22), "side": (1, -0.10, 0.10), "back": (-0.45, 1, 0.40)}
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
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree

    sys.path[:0] = [KIT, os.path.join(ART, "build")]
    import dsart as ds
    import posed
    from posed import move

    model, m = posed.script(name), posed.monkey()
    co, tris, P, J, dominant, of = m.co, m.tris, m.parts, m.joints, m.dominant, m.of
    if baked:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(ART, "out", name, name + ".glb"))
        shoes = {o.name.split(".")[0]: o for o in bpy.data.objects if o not in before and o.type == "MESH"}
        for o in shoes.values():
            o.data.transform(o.matrix_world)
            o.matrix_world.identity()
    else:
        shoes = {o.name: o for o in ds.as_list(model.build(os.path.join(ART, "out", name)))}

    rest = {k: np.array([v.co[:] for v in o.data.vertices]) for k, o in shoes.items()}
    faces = {k: [p.vertices[:] for p in o.data.polygons] for k, o in shoes.items()}
    trees = {k: BVHTree.FromPolygons(rest[k].tolist(), faces[k]) for k in rest}

    # ---- bare foot past the shoe: a spot on it that sees out in any direction (the floor and the leg above don't count)
    foot = np.where(dominant == P.index("LeftFoot"))[0]
    T = co[tris[np.isin(tris, foot).all(1)]]
    rng = np.random.default_rng(3)
    area = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1)
    k, r = rng.choice(len(T), 4000, p=area / area.sum()), rng.random((4000, 2))
    r[r.sum(1) > 1] = 1 - r[r.sum(1) > 1]
    spots = T[k, 0] + r[:, :1] * (T[k, 1] - T[k, 0]) + r[:, 1:] * (T[k, 2] - T[k, 0])
    ways = [Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) for e in (-0.9, -0.4, 0.0, 0.35) for a in np.linspace(0, 6.1, 16)]
    seen = [q for q in spots if any(trees["LeftFoot"].ray_cast(Vector(q), d)[0] is None for d in ways)]
    print(f"[fit] bare foot seen past the shoe: {len(seen)} of {len(spots)} spots", [tuple(np.round(q, 2)) for q in seen[:6]])

    # ---- every frame of the clips
    leg = {part: np.where(dominant == P.index("Left" + part))[0] for part in ("LowerLeg", "UpperLeg")}
    bare = {s: np.where(dominant == P.index(s))[0] for s in rest}
    bare_faces = {}
    for s, own in bare.items():
        index = np.full(len(co), -1)
        index[own] = range(len(own))
        bare_faces[s] = [t for t in index[tris].tolist() if min(t) >= 0]
    axis = J["LeftFoot"]
    turn_of = lambda A: ((np.degrees(np.arctan2(A[:, 1] - axis[1], A[:, 0] - axis[0])) + 360) // 10).astype(int) % 36
    rim = np.full(36, 0.0)                                   # how high the shoe reaches, for each direction from the ankle
    np.maximum.at(rim, turn_of(rest["LeftFoot"]), rest["LeftFoot"][:, 2])
    rim = np.minimum(rim, np.minimum(np.roll(rim, 1), np.roll(rim, -1)))
    for clip in ("walkNew", "runNew", "walkOld", "runOld", "crouch"):
        count = m.frames(clip)
        near, near_bare, hit, out, low = [], [], [], {part: [] for part in leg}, []
        for f in range(count):
            M = of(clip, f / max(1, count - 1))
            V = {s: move(M[s], rest[s]) for s in rest}
            tree = {s: BVHTree.FromPolygons(V[s].tolist(), faces[s]) for s in rest}
            if tree["LeftFoot"].overlap(tree["RightFoot"]):
                hit.append(f)
            near.append(min(tree["RightFoot"].find_nearest(Vector(q))[3] for q in V["LeftFoot"][::3]))
            now = m.skin(M)
            skin = BVHTree.FromPolygons(now[bare["RightFoot"]].tolist(), bare_faces["RightFoot"])
            near_bare.append(min(skin.find_nearest(Vector(q))[3] for q in now[bare["LeftFoot"]][::2]))
            for part, own in leg.items():                    # out: nothing of the shoe further out from the ankle's axis
                deep = (0.0, None)
                local = move(np.linalg.inv(M["LeftFoot"]), now[own])
                for q in local[(local[:, 2] < rim[turn_of(local)] - 0.05) & (local[:, 2] > 0.2)]:
                    away = Vector((q[0] - axis[0], q[1] - axis[1], 0)).normalized()
                    if trees["LeftFoot"].ray_cast(Vector(q), away)[0] is None:
                        deep = max(deep, (trees["LeftFoot"].ray_cast(Vector(q), -away)[3] or 0.0, tuple(q.round(2).tolist())), key=lambda d: d[0])
                out[part].append(deep)
            low.append(min(v[:, 2].min() for v in V.values()) - now[:, 2].min())
        print(f"[fit] {clip}: shoes at least {min(near):.3f} studs apart (bare feet {min(near_bare):.3f}), touching in frames {hit} of {count}; "
              f"shin out through the shoe by {max(out['LowerLeg'], key=lambda d: d[0])}, thigh {max(out['UpperLeg'], key=lambda d: d[0])}; lowest point {min(low):.3f} from the bare monkey's")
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
    ds._light("Key", "AREA", Vector((-4, -6, 6)), Vector((0, 0, 1)), 260, "#fff4e8", size=6)
    data = bpy.data.cameras.new("Cam")
    data.type, data.ortho_scale = "ORTHO", 2.75
    camera = bpy.data.objects.new("Cam", data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    folder = os.path.join(ART, "out", name, "fit")
    os.makedirs(folder, exist_ok=True)
    for i, (clip, at) in enumerate(SHOW):
        M = of(clip, at)
        m.show(m.obj, m.skin(M))
        for s, o in shoes.items():
            m.show(o, move(M[s], rest[s]))
        for view, direction in VIEWS.items():
            d = Vector(direction).normalized()
            middle = Vector((0, -0.05, 0.95))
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
