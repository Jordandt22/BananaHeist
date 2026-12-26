# Handoff: 3D Modeling 1

Updated 2026-12-25.

## Now: the round vault door and its frame, approved and baked, waiting for the guard test ([[2026-12-25 55 Vault door model approved]])

- **Next:** run `Art/kit/vault_walk_test.luau` on the server during any playtest (about a minute, saves nothing; not run yet). If guards pass, upload `Art/out/VaultDoor/VaultDoor.glb` and `Art/out/VaultFrame/VaultFrame.glb`: the creator has already approved that upload. If they get stuck, change `VaultFrame.py`, show the creator again and bake again.
- Not uploaded, nothing in the place. Pictures: `Art/out/VaultDoor/look_compare.png` and `look_in_frame.png`.
- Files: `Art/build/VaultDoor.py` (door and wheel), `Art/build/VaultFrame.py` (ring, sill with ramp, lip the door closes into). `Art/kit/vault_scene.py` renders both together and tests the swing (`--test` for the test only).
- Size: door 13.4 studs across, way through 8.1 wide at the sill and 11.5 high, sill 1.6 above the floor. It grew from 11.2 so guards fit. Map Building has reserved the space in [[Map Plan]].
- Checked in Blender, every 3 degrees from shut to folded back (180): the door never touches the frame or floor. **Not tested: guards walking through.** On the vault side the sill is steep because the door shuts right behind it; a hidden collision wedge may be needed there.
- Agreed with Coding: a Model tagged `VaultDoor` with the pivot on the hinge pin (`POINTS` in `VaultDoor.py`), `SwingDegrees = -180`, parts `Door` (PrimaryPart) and `Wheel`. The wheel turns by multiples of 60 degrees. The frame is a separate model with a real hole in its collision. **Don't put the door in the place before Coding's swing code is in:** today's code slides it sideways. Coding waits for the creator before writing that code.
- Map Building cuts the wall hole and moves the card reader when the door goes in.

**Queue after this (from Ideas & Docs, 2026-12-25):** bank manager; getaway van (`Reference Images/map/van.png`, two rear doors as separate pieces, about 16 x 8 x 9, agree the spot with Map Building); old lady, businessman, tourist. The loot bag is ours too, but its picture isn't approved yet.

## Done: the player monkey ([[2026-12-25 28 Monkey in the place]])

- `ServerStorage.Characters.Monkey`, place version 20. Look approved by the creator on 2026-12-25. IDs in `Art/assets.json`.
- **Everyone plays as it** ([[2026-12-25 42 Everyone plays as the monkey]]). The server copies this model when it starts, so replacing it under the same name updates every player. Not tested: holding a tool.
- **To check from 2026-12-27:** Coding's two-player windows print "No asset content representation found" for 70575566979635 (the monkey's texture pack) and 79411171421553 (the bandana's). Both are approved, active and set on the stored parts. New packs do this for a day or more and the parts still draw (see [[Tool Notes]]). If it still prints then, or something looks untextured, look into it.
- **Banana bag:** Coding reports (2026-12-25) that the creator chose "Small bag on back". Stand-in: 1.8 wide, 0.7 high, 1.3 deep, centred on `BodyBackAttachment`; the code tips `Tail1` down 60 degrees while it is carried. Coding reports that it works in Play.
  - A real bag must stay within that size: `ServerStorage.Props.BananaBag`, a Model whose PrimaryPart is as large as the whole bag (the code uses its depth to rest it against the back). No brief or approved look yet.
  - The space: 1.45 to 2.2 studs above the feet with the tail tipped down. Higher hits the head, lower hits the tail.
- Files: `Art/build/Monkey.py`; baked `Art/out/Monkey/Monkey.glb`; rigged `Art/out/Monkey/rig/Monkey_R15.glb` with `rig.json` and `poses.png`.

## Done: the bandana ([[2026-12-25 44 Bandana on the monkey]])

- `Bandana`, welded to `Head` in the stored monkey, place version 29. Blue by default. Coding gives each player a colour from `BandanaConfig` ([[2026-12-25 48 Each player gets their own bandana colour]]): blue, yellow and green seen in a three-player test, pink not yet seen in the game.
- If it changes: `py -3 Art/kit/make.py Bandana --bake`, then `py -3 Art/build/Bandana.py` (fills the black unused texture space, which would darken the colour far away), upload `Bandana.glb`, clear the MetalnessMap, put it at (0.0002, 3.1596, 0.2983) with the monkey at the origin and weld it to `Head`.
- **Replacing the whole monkey removes the bandana:** move it over to the new one. If the head's shape changes, rebuild the bandana too.
- Clears the bag: with the bag on in Play, the lowest cloth was at height 2.75 and the bag's top at 2.38.

## If it changes

1. Shape or paint: `py -3 Art/kit/make.py Monkey --bake` (message 3D Modeling 2 first).
2. Joints or weights (`RIG` and `rig_weights` in `Monkey.py`): `blender -b --factory-startup -P Art/kit/rig15.py -- Monkey --poses`. Seconds, no new bake.
3. Upload `Monkey_R15.glb` with `open_cloud_invoke`. `get_permissions` lists only DeadSeam/Art, but the upload from BananaHeist/Art was accepted. Ask the creator before each new upload.
4. Studio turn, then `Art/kit/rig15_place.luau` with `FOLDER = ""`, `NAME = "Monkey"`, `EXTRAS = { Tail = "LowerTorso" }` and the points from `rig.json`. It refuses to replace a model that is already there: swap the whole model. Show a copy in Workspace once, copy its SurfaceAppearances into the stored model, then save.

## Next

The queue is at the top of this note. 3D Modeling 2 has the banana crate, burly guard, teller and the rest.

## Traps found

- `ds.join` drops the material slots of parts without materials: give every part its materials before joining.
- Flat soles at exactly the same height flicker and bake dark: give each its own height (0.004 studs apart is enough).
- Crease shading on overlapping shapes baked dark, jagged lines where they meet. The shade in `paint` stays bright where there is no light at all.
- Two colours in one texture patch give a stepped edge: `detail` gives each material its own patches.
- An extra skinned mesh is imported with no joint, and it and its first bone sit too low by the root's height. `rig15_place.luau` fixes both.
- Meshes take a few seconds to load in Studio: a picture taken at once shows broken shapes.
- Studio's daylight is bluish: pink turns lilac and yellow greenish. Pick tints from Studio pictures, not from Blender renders.
- 3D Modeling 2 also runs headless Blender: check that no `blender.exe` is running before each build. Two waiting sessions can start in the same second, so check again right after starting and let one stop.
