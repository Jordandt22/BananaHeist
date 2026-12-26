# Handoff: 3D Modeling 2

Updated 2026-12-26.

## Now

Queue from Ideas & Docs (2026-12-25), one at a time, each with its own approval: van, drill, card reader and keycard are done (see below). So is the young clerk. Left: the senior advisor (`characters/civilian_advisor.png`). Staff are scenery in version 1 ([[2026-12-25 69 Bank staff models stay in version 1]]): agree with Map Building where they stand. 3D Modeling 1 has the teller. The customers wait for version 2 ([[2026-12-25 56 Gameplay details approved, civilians to version 2]]). The banana peel picture is approved too ([[2026-12-25 71 Banana peel reference approved]]), but the model moved to version 2 ([[2026-12-26 97 Drill, peel and star system to version 2]]). The banana gun is 3D Modeling 1's: in the place, with a second version coming.

**The van and the drill are in the place**, version 61, tested in Play ([[2026-12-25 88 Getaway van and drill in the place]]). Map Building parked the van in the street, version 62, and walked a monkey into it. Nothing left for me.

- Van: `ServerStorage.Props.GetawayVan`, model 134743060351575, `Art/build/Van.py`. Nose to -Z, pivot on the ground in the middle. 16.3 long, 8 wide (8.84 over the mirrors), 8.95 high. Doors and wheels are separate parts with pivots on hinge and axle; door attribute `OpenAngle` -95 / 95. Invisible boxes in `Collision`, made in Studio: after a new upload swap only the meshes.
- Drill: `ServerStorage.Props.Drill`, model 132371059127465, `Art/build/Drill.py`. Pivot in the grip, bit to -Z; `Bit` spins about its own Z axis. With the arm straight forward it clears the monkey's face by 0.09 studs, at 70 degrees it touches the cheek. No code uses it yet.

**The card reader and keycard are in the place**, version 69 ([[2026-12-26 96 Card reader and keycard approved and in the place]]). Model 131837107245398, `Art/build/CardReader.py` for both.

- `ServerStorage.Props.CardReader` (parts `Casing`, `Lens`): on the wall at (-11.5, 3.5, -17.5) since version 70, tag on `Lens`, red block retired. Map Building reports: in Play the card opened the vault and the lamp went from red to green ([[2026-12-26 98 Card reader placed, street longer]]). `Lens` has no SurfaceAppearance, so the code's colour shows. Both CanCollide off: the clear-line ray respects CanCollide, not CanQuery.
- `ServerStorage.Props.Keycard` (part `Card`): in use by the game. Coding reports (2026-12-26): in a real heist it was stolen from the manager, dropped, picked up and used at the reader, all working.

**The young clerk is in the place**, version 74, tested in Play ([[2026-12-26 107 Young clerk approved and in the place]]): `ServerStorage.Characters.Clerk`, model 75009228913853, `Art/build/Clerk.py`. No `WideArms`. Map Building placed the teller and the clerk behind the counter (`Workspace.Bank.TellerArea.Staff`, version 77), on a wooden step with its top at Y 2.5. The advisor's spot is (-7.2, 2.5, 6.8), facing the lobby; tell Map Building when that model is in the place, and they ask the creator about placing it. If his hands brushing the trousers ever bothers the creator, rest his arms further out (`ARM` in the script, now 22 degrees) and bake again.

**Next: the senior advisor.** The creator gave this session the go-ahead (2026-12-26), to start once their own playtest is over. 3D Modeling 1 knows.

- For the advisor: the uniform is in `Art/build/Teller.py`, from `VEST_ROWS` to the bow tie; the shirt front is painted in `materials()`. Copy it (3D Modeling 1 agreed). 3D Modeling 1 reports: a stiff skirt needs low hip joints (1.05 studs, not 1.27), or the knee comes through; see `RIG` and the poses "step" and "run" there. Not yet tested in Play.
- Joint angles of the game's four walk and run clips: [[2026-12-25 90 Bank teller in the place]]. 3D Modeling 1 tried all four on the teller in Play. For a skirt: hips at 1.05, knees at 0.66, arms resting about 29 degrees out, `WideArms` on (without it a hand goes 0.14 studs into the skirt). For trousers: try both sets and look at the hands.

## Done, in the game

Details of all of these: [[3D Modeling 2 - before the Studio turn with van and drill]].

- **Burly guard:** `Characters.Guards.Big`, model 77897655574706, `Art/build/GuardBig.py`, entry 61. `WideArms` = true; set it again after a swap. His feet sink and float; only walk animations of his own would fix that, the creator's decision (entry 76).
- **Banana crate:** `Props.BananaCrate`, model 95030439548922, `Art/build/BananaCrate.py`. Three copies stand in the vault.
- **Round guard:** `Characters.Guards.Round`, model 84398106377658, `Art/build/GuardRound.py`, entry 37. `WideArms` = true. Arms rest 35 degrees out, any lower and they sink into his belly.
- **Tall guard:** `Characters.Guards.Tall`, entry 22. To change him: `make.py GuardTall --bake`, then `blender -b --factory-startup -P Art/kit/rig15.py -- GuardTall --poses`, upload `rig/GuardTall_R15.glb`, swap the whole model.
- Shape tools for every human: `Art/kit/human.py`.
- **To check from 2026-12-27:** the round guard's texture pack 94411889689062 logged "No asset content representation found" on 2026-12-25 (see [[Tool Notes]]). If it still does, or he looks untextured, look into it.

## Next

1. The senior advisor, after the creator's playtest: preview first, then their approval.
2. Rules for the next humans: arms 12 degrees out from straight down unless the body is in the way, joints unrotated (agreed with Coding), so shared animations look alike. Bank staff stand directly in `ServerStorage.Characters`, like the teller and the clerk. After placing one, check the clips in Play, hands and feet.
3. Small fault left on the tall guard: at one wrist a few faces share texture space (194 of 2048 x 2048 texels). Nobody has seen it in the game; fix it if he is ever baked again.

## Traps found

- **Invisible floor blocks must reach under the walls** by 2 studs, or a character that leans on the wall sinks half a stud: Roblox feels for the floor a little ahead of the feet.
- **CollisionFidelity only sticks once the part is in the place**, and the importer turns every GLB half round about Y (3D Modeling 1). With Blender (x, y, z) to Roblox (-x, z, y) that is already counted in.
- **An outline moved inward by more than its corner radius crosses itself**, and Blender's cut comes out empty without an error. `subtract` in `Van.py` stops with a message; `shrink` in `Drill.py` never crosses.
- **Blender's previews show both sides of a face, Roblox only the front.** Test with rays from outside before uploading.
- **Thin ledges and thin painted lines break into dashes in Studio** (belt top, lash line, a painted smile). Slope or round ledges, paint lash lines as bands, and make mouths thin shapes.
- **Faces buried where shapes meet bake dark and bleed out along the join.** Keep faces with no light at all bright in the paint (`paint` in `Monkey.py`, `shaded` in `Drill.py`).
- **An arm close to a big belly tears the cloth** when shirt and sleeve are one skin. Make each sleeve a closed piece with a round end inside the shoulder (`GuardRound.py`).
- **Two close parts with the same `detail` weight can share texture space.** Give one a slightly different weight (0.91) and run `uvcheck.py`.
- A painted face needs its own patch in the texture, laid out from the front (`detail` in `GuardRound.py`).
- Skin under clothes pokes through when a joint bends: cut it off just inside the cuff.
- Unbaked paint slides over a posed model. Judge poses on the baked one.
- QuadriFlow refuses a skin with a pinched edge without an error; `quads()` tries other grids.
- One material on several parts paints all of them: limit painted hair to its place.
