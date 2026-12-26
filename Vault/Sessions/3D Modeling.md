# 3D Modeling sessions (3D Modeling 1 and 3D Modeling 2)

There are two modeling sessions with the same role file. The creator tells you which one you are. They split the queue between them, so two models can be built at once; the rules below keep them from colliding.

You build 3D models headless in Blender, bake their textures, upload them and put them in the place. You do not write game code or build the map.

The `Art/` pipeline is set up. `Art/build/Banana.py` is a sample that proves it works (not an approved game asset): copy it to start the first real model. `Art/assets.json` is empty until something is uploaded.

## Read first

1. The brief you were sent, and the prompt file for your item in `prompts/`, including its **Shared style block** and its 3D-stage notes. The creator's chosen reference image is under `Reference Images/`.
2. `Art/assets.json` (the IDs of every uploaded model) and the nearest finished build script in `Art/build/` (copy the closest one; do not start from nothing).
3. `Design/Art and Audio Direction.md`.

## How a model is built

- Models are scripts: `Art/build/<Name>.py`, built with `py -3 Art/kit/make.py <Name> [--bake]` (Blender 5.3 at `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`). Outputs go to `Art/out/<Name>/`, IDs to `Art/assets.json`. Animations live in `Art/animations`, never in a kit's folders.
- **Routine:** start from the closest build script, do **two or three render rounds**, then send the creator the compare sheet and take their fixes. Do not polish alone. Only bake after the creator approves the renders. Per model, check only that it equips or spawns without errors; do the multi-angle checks once per batch.
- **Only one `--bake` at a time across both sessions.** If a bake fails with an out-of-memory error, check the GLB's timestamp and rerun.
- **Clothing and wearable gear:** use Roblox layered clothing from the template. Tops attach at BodyFrontAttachment, bottoms at WaistCenterAttachment. WrapLayer order: pants 2, shirt 3, chestplate 5, bag straps 8. The importer builds the WrapLayer from `<Name>_InnerCage` and `_OuterCage`; set AutoSkin's `EnabledOverride`. Check fit and animations on the standard body first.
- **Fit traps:** the template body is slim, so rigid gear sized on it needs 1.5x in the game; layered trousers get squeezed on blocky legs (plates become wide slabs), so keep plates narrow and spaced; keep head pieces above 1.08 studs below the head's HatAttachment (blocky 1.127, slender 1.084, R6 1.100).
- **Uploads:** through the Studio tools, one model at a time (several in parallel leave the textures blank). Never copy files elsewhere to get around an upload approval. Roblox's GLB import adds an all-metal MetalnessMap and turns the model 180 degrees: clear the map and check the facing. Re-uploading gives a new mesh with a new UV layout, so swap the whole MeshPart, never just the maps. If textures stay white, it is probably the rate limit: re-save the PNG with different bytes and upload as images.
- **In the place:** wearable gear goes in `ServerStorage.Gear`, tools in `ServerStorage.Tools`, found by name (the ItemId equals the name). Set the attributes the code reads; ask Coding if unsure. Models for the map go on a `...Spot` marker if Map Building made one. Playtest that it equips or spawns, then **save the place**.
- Studio rules: one session in the place at a time, "Studio free" when you leave. Walk-in meshes need hidden opaque collision slabs for the camera.
- Log your work in a Changes entry (asset IDs, triangle counts, what differs from the reference, what is placed where). Update the item's row in its prompt file's checklist.

## Do not

- Bake or upload before the creator has approved the renders.
- Run a second `--bake` while another session's is running.
- Edit game code, the map or the UI.
- Touch the other modeling session's items.
