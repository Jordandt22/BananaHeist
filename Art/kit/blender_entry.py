"""Runs inside Blender (started by kit/make.py): builds one model from build/<Name>.py, renders previews and,
with --bake, bakes its maps and exports out/<Name>/<Name>.glb.

    blender -b --factory-startup -P kit/blender_entry.py -- <Name> [--bake]
"""
import importlib.util
import json
import os
import sys
import time

KIT = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(KIT)
sys.path.insert(0, KIT)

import bpy  # noqa: E402

import dsart as ds  # noqa: E402


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    name, bake = args[0], "--bake" in args
    spec = importlib.util.spec_from_file_location(name, os.path.join(ART, "build", f"{name}.py"))
    model = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(model)
    out = os.path.join(ART, "out", name)
    os.makedirs(out, exist_ok=True)

    started = time.time()
    ds.reset()
    built = ds.as_list(model.build(out))    # one object, or several (each gets its own maps and mesh)
    # layered clothing cages (custom property "cage"): exported with the model, never baked or rendered
    cages = [o for o in built if o.get("cage")]
    # a stock sheet (custom property "bake_only"): baked for the meshes that share its maps ("maps_from"), never
    # rendered or exported
    sheets = [o for o in built if o.get("bake_only")]
    objs = [o for o in built if not o.get("cage") and not o.get("bake_only")]
    for c in cages + sheets:
        c.hide_render = True
    lo, hi = ds.bounds(objs)
    stats = {"name": name, "triangles": ds.tris(objs), "parts": {o.name: ds.tris(o) for o in objs},
             "size_studs": [round(v, 3) for v in (hi - lo)],
             "materials": sorted({m.name for o in objs for m in o.data.materials})}
    if cages:
        stats["cages"] = {o.name: ds.tris(o) for o in cages}
    if hasattr(model, "REPORT"):            # build checks worth keeping (cage fit, clearances)
        stats["report"] = model.REPORT
    if hasattr(model, "POINTS"):            # named points the game needs (attachments), in Blender studs
        stats["points"] = {k: [round(v, 4) for v in p] for k, p in model.POINTS.items()}
    print(f"[make] {name}: {stats['triangles']} triangles {stats['parts']}, {stats['size_studs']} studs (x, y, z)")
    preview_dir = os.path.join(out, "preview")
    views = getattr(model, "VIEWS", None)   # camera directions, if the model's reference is not seen from the front
    # render size, for a model that is wider than it is tall (a machine): (width, height) in pixels
    res = {"res": model.PREVIEW_RES} if hasattr(model, "PREVIEW_RES") else {}
    ds.previews(objs, preview_dir, prefix="paint", views=views, **res)
    if hasattr(model, "fit"):               # the model on stand-in body parts, to check how it sits
        proxies = model.fit(ds)
        ds.previews(objs + proxies, preview_dir, prefix="fit", dark=False, views=views, **res)
        for p in proxies:
            bpy.data.objects.remove(p, do_unlink=True)
    if bake:
        final, stats["maps"], baked = [], [], {}
        for o in sheets + objs:
            if o.get("maps_from"):
                continue
            o.hide_render = False               # Blender refuses to bake an object that is hidden from renders
            emit = [m for m in o.get("emit", "").split(",") if m]      # materials that glow: an emissive mask
            images = ds.bake(o, o.name, out, size=o.get("tex_size", getattr(model, "TEX_SIZE", 1024)), samples=64,
                             emit=emit)
            ds.use_baked(o, o.name, images)
            baked[o.name] = o.data.materials[0]
            stats["maps"] += [os.path.join(out, f"{o.name}_{k}.png")
                              for k in ("Color", "Normal", "Rough") + (("Emissive",) if emit else ())]
            if o in sheets:
                o.hide_render = True
                continue
            final.append(o)
            # pieces baked onto o's maps but exported as meshes of their own: "piece" face attribute 1, 2, ...
            for value, piece in enumerate(filter(None, o.get("pieces", "").split(",")), start=1):
                final.append(ds.split_piece(o, value, piece))
        # a mesh with the custom property "maps_from" = another object's name has the same UVs as that object (a
        # reshaped copy: the backpack full and empty) and shares its baked maps and material instead of its own
        for o in objs:
            if o.get("maps_from"):
                o.data.materials.clear()
                o.data.materials.append(baked[o["maps_from"]])
                o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
                final.append(o)
        stats["meshes"] = {o.name: ds.tris(o) for o in final}
        ds.previews(final, preview_dir, prefix="baked", views=views, **res)
        final += cages
        glb = os.path.join(out, f"{name}.glb")
        ds.export_glb(final, glb)
        stats["glb"] = glb
        # Roblox puts a MeshPart's origin at its bounding-box centre: attachments are placed relative to these
        stats["pivots"] = {}
        for o in final:
            o_lo, o_hi = ds.bounds(o)
            stats["pivots"][o.name] = [round(v, 4) for v in (o_lo + o_hi) / 2]
    stats["seconds"] = round(time.time() - started, 1)
    with open(os.path.join(out, "stats.json"), "w") as f:
        json.dump(stats, f, indent=2)


try:
    main()
except Exception:
    import traceback

    traceback.print_exc()
    sys.exit(1)
