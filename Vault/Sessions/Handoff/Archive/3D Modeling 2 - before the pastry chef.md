# Handoff: 3D Modeling 2

Updated 2026-12-26.

## Now

Queue from Ideas & Docs (2026-12-25), one at a time, each with its own approval: van, drill, card reader and keycard are done (see below). So are the young clerk and the senior advisor. The jogger and the guard baton wait for approval; then the chef. Staff are scenery in version 1 ([[2026-12-25 69 Bank staff models stay in version 1]]): agree with Map Building where they stand. 3D Modeling 1 has the teller. The customers wait for version 2 ([[2026-12-25 56 Gameplay details approved, civilians to version 2]]). The banana peel picture is approved too ([[2026-12-25 71 Banana peel reference approved]]), but the model moved to version 2 ([[2026-12-26 97 Drill, peel and star system to version 2]]). The banana gun is 3D Modeling 1's: in the place, with a second version coming.

**The van and the drill are in the place**, version 61, tested in Play ([[2026-12-25 88 Getaway van and drill in the place]]). Map Building parked the van in the street, version 62, and walked a monkey into it. Nothing left for me.

- Van: `ServerStorage.Props.GetawayVan`, model 134743060351575, `Art/build/Van.py`. Nose to -Z, pivot on the ground in the middle. 16.3 long, 8 wide (8.84 over the mirrors), 8.95 high. Doors and wheels are separate parts with pivots on hinge and axle; door attribute `OpenAngle` -95 / 95. Invisible boxes in `Collision`, made in Studio: after a new upload swap only the meshes.
- Drill: `ServerStorage.Props.Drill`, model 132371059127465, `Art/build/Drill.py`. Pivot in the grip, bit to -Z; `Bit` spins about its own Z axis. With the arm straight forward it clears the monkey's face by 0.09 studs, at 70 degrees it touches the cheek. No code uses it yet.

**The card reader and keycard are in the place**, version 69 ([[2026-12-26 96 Card reader and keycard approved and in the place]]). Model 131837107245398, `Art/build/CardReader.py` for both.

- `ServerStorage.Props.CardReader` (parts `Casing`, `Lens`): on the wall at (-11.5, 3.5, -17.5) since version 70, tag on `Lens`, red block retired. Map Building reports: in Play the card opened the vault and the lamp went from red to green ([[2026-12-26 98 Card reader placed, street longer]]). `Lens` has no SurfaceAppearance, so the code's colour shows. Both CanCollide off: the clear-line ray respects CanCollide, not CanQuery.
- `ServerStorage.Props.Keycard` (part `Card`): in use by the game. Coding reports (2026-12-26): in a real heist it was stolen from the manager, dropped, picked up and used at the reader, all working.

**The young clerk is in the place**, version 74, tested in Play ([[2026-12-26 107 Young clerk approved and in the place]]): `ServerStorage.Characters.Clerk`, model 75009228913853, `Art/build/Clerk.py`. No `WideArms`. Map Building placed the teller and the clerk behind the counter (`Workspace.Bank.TellerArea.Staff`, version 77), on a wooden step with its top at Y 2.5. The advisor's spot is (-7.2, 2.5, 6.8), facing the lobby. If his hands brushing the trousers ever bothers the creator, rest his arms further out (`ARM` in the script, now 22 degrees) and bake again.

**The senior advisor is in the place**, version 88, tested in Play ([[2026-12-26 120 Senior advisor approved and in the place]]): `ServerStorage.Characters.Advisor`, model 121817051397761 (133823729263863 is an unused earlier upload), `Art/build/Advisor.py`. No `WideArms`. Map Building set her behind the counter at (-7.2, 2.5, 6.8), version 89.

- Arms rest 38 degrees out: any lower than 36 and the hands touch the skirt.
- Hips at z 1.00 and a little forward (y -0.06), knees at z 0.58 at the back of the leg (y 0.10), bending over a band from z 0.46 to 0.90. With the knee at the front the bare skin folded.
- Skirt and waistcoat have a short painted shadow (0.09), and under the arms it is faded out by position (`under_arm`, 3D Modeling 1's idea). Otherwise hands and sleeves leave a dark spot that stays when they move.
- Left as it is: her lower shoe sinks up to 0.42 studs in the walk. Only the tip of a tilted shoe shows it, and she does not walk in the game.

**Waiting for the creator's approval: the jogger** (`characters/civilian_jogger.png`). Built and pose-tested on 2026-12-26, not baked, not uploaded. `Art/build/Jogger.py`, sheet `Art/out/Jogger/jogger_for_approval.png`, 21,979 triangles, 5.62 studs high, split into the 15 parts without errors.

- After approval: bake, `uvcheck.py`, rig, upload, then `ServerStorage.Characters.Customers`. In Play use `/star` and `/calm`. Look at the Head's box collider: the ponytail makes it 2.26 studs deep.
- No `CrouchDrop` needed: hips at y 0.05 keep her feet flat in the scared crouch (at y 0 they sank 0.09).
- Arms rest 25 degrees out. In the newer walk a hand brushes her thigh for a moment (0.08 studs).
- Sleeve weights go by distance from the arm's axis. By height alone the flared hem counted as sleeve and tore.

**Also waiting for the creator's approval: the guard baton** (`map/guard_baton.png`, [[2026-12-26 127 Guard baton reference approved]]). Built on 2026-12-26, not baked, not uploaded. `Art/build/GuardBaton.py`, sheet `Art/out/GuardBaton/guard_baton_for_approval.png`, 4,950 triangles, 2.6 studs long, one mesh.

- After approval: bake, `uvcheck.py`, upload, then `ServerStorage.Props.GuardBaton`, a Model whose PrimaryPart has the attachment `Grip` (`GuardAttack.luau`, `Held.luau`). Origin in the middle of the straight grip, shaft to +Y, side handle to -Z. Coding agreed to this grip.
- Tested in Blender with the finished guards in the code's three poses (carry, wind-up, strike): clear of body and arms, with one exception. In the wind-up the tall guard's hand and the baton's bottom end go 0.09 studs into his ear; the pose does that without a baton too. Swinging the arm 10 degrees outward clears it. Coding has the numbers.
- The burly guard's hand hides a baton of normal size: he needs it 1.5 times as big, the round guard 1.15. Once the creator approves the look and the sizes, tell Coding: they then build the arm change and a number attribute `PropScale` (1 when missing, scales the Grip too) and check it in Play. I set `PropScale` on `Guards.Big` and `Guards.Round`.

- Test real clip frames without Studio: `Art/kit/clipcheck.py` and the joint angles in `Art/kit/clips.json` (both by 3D Modeling 1). `Art/kit/holes.py` finds spots where you see inside a model.

- 3D Modeling 1 reports: a stiff skirt needs low hip joints (1.05 studs, not 1.27), or the knee comes through; see `RIG` and the poses "step" and "run" in `Art/build/Teller.py`.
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

1. The jogger and the baton: wait for the creator's approval, then the steps above.
2. For version 2, relayed by Ideas & Docs (2026-12-26): after the baton the chef (`characters/civilian_chef.png`), with its own preview and approval. 3D Modeling 1 takes the other customers. No guard pistol until the creator approves a picture. Coding reports (2026-12-26): approved customers go in the folder `ServerStorage.Characters.Customers`, built like the staff models; the code uses everyone in that folder in turn. Scared customers crouch with their hands on their head, by code, so keep the standard R15 joints and attachments, and test that pose before showing them. A stiff long coat needs the number attribute `CrouchDrop` (old lady 0.15).
3. Rules for the next humans: arms 12 degrees out from straight down unless the body is in the way, joints unrotated (agreed with Coding), so shared animations look alike. Bank staff stand directly in `ServerStorage.Characters`, like the teller and the clerk. After placing one, check the clips in Play, hands and feet.
4. Small fault left on the tall guard: at one wrist a few faces share texture space (194 of 2048 x 2048 texels). Nobody has seen it in the game; fix it if he is ever baked again.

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
