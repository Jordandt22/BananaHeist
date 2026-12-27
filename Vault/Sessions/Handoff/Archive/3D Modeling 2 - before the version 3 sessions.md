# Handoff: 3D Modeling 2

Updated 2026-12-26.

## Now

**The pastry chef is in the place**, version 114, tested in Play ([[2026-12-26 157 Pastry chef approved and in the place]]): `ServerStorage.Characters.Customers.Chef`, model 131474336827101, `Art/build/Chef.py`. `WideArms` = true (set it again after a swap), no `CrouchDrop`, `arm_turn` 0: turned in any further, his cuffs go into the belly. Nothing is waiting for approval. Full details of the older models: [[3D Modeling 2 - before the pastry chef]].

- Jaw and neck blend over 0.24 studs. At 0.08 the corner showed a zigzag of hard edges when the walk tips his head back.
- The jacket is low inside the scarf at the front and high at the back; low at the back opened a strip of skin.
- `uvcheck.py` counts 7 overlapping texels inside the collar, never seen.
- Texture pack 101672565514573, made 2026-12-26 at about 12:45 UTC.
- Coding reports (2026-12-26): knocked out with three hits in a one-player Play, he lies flat on the floor and looks right, no script errors. Still not tested: two players, a phone.

Older models, all in the place:

- **Van** (`Art/build/Van.py`): after a new upload swap only the meshes; the invisible boxes in `Collision` were made in Studio.
- **Drill** (`Art/build/Drill.py`): pivot in the grip, bit to -Z, `Bit` spins about its own Z axis. In use by the game.
- **Card reader and keycard** (`Art/build/CardReader.py`): `Lens` has no SurfaceAppearance, so the code's colour shows.
- **Young clerk** (`Art/build/Clerk.py`): no `WideArms`. If his hands brushing the trousers ever bothers the creator, raise `ARM` from 22 degrees and bake again.

**The senior advisor is in the place**, version 88, tested in Play ([[2026-12-26 120 Senior advisor approved and in the place]]): `ServerStorage.Characters.Advisor`, model 121817051397761 (133823729263863 is an unused earlier upload), `Art/build/Advisor.py`. No `WideArms`. Map Building set her behind the counter at (-7.2, 2.5, 6.8), version 89.

- Arms rest 38 degrees out: any lower than 36 and the hands touch the skirt.
- Hips at z 1.00 and a little forward (y -0.06), knees at z 0.58 at the back of the leg (y 0.10), bending over a band from z 0.46 to 0.90. With the knee at the front the bare skin folded.
- Skirt and waistcoat have a short painted shadow (0.09), and under the arms it is faded out by position (`under_arm`, 3D Modeling 1's idea). Otherwise hands and sleeves leave a dark spot that stays when they move.
- Left as it is: her lower shoe sinks up to 0.42 studs in the walk. Only the tip of a tilted shoe shows it, and she does not walk in the game.

**The jogger is in the place**, version 100, tested in Play ([[2026-12-26 138 Jogger approved and in the place]]): `ServerStorage.Characters.Customers.Jogger`, model 134419726218337, `Art/build/Jogger.py`. No `WideArms`, no `CrouchDrop`.

- Hips at y 0.05 keep her feet flat in the scared crouch (at y 0 they sank 0.09). Arms rest 25 degrees out.
- Sleeve weights go by distance from the arm's axis. By height alone the flared hem counted as sleeve and tore.

**The guard baton is in the place**, version 100 ([[2026-12-26 137 Guard baton approved and in the place]]): `ServerStorage.Props.GuardBaton`, model 121915662074726, `Art/build/GuardBaton.py`. `PropScale` 1.5 on `Guards.Big` and 1.15 on `Guards.Round`: set it again after swapping a guard. Coding reports (2026-12-26): a real swing by the burly guard lands, all three guards look right in the wind-up, nothing goes into a head, and two players see the same. In the wind-up the baton points down behind the back, so from the front you mostly see the raised arm; that is the stand-in pose, not the model.

**The guard gun is in the place**, version 112, tested in Play ([[2026-12-26 155 Guard gun approved and in the place]]): `ServerStorage.Props.GuardGun`, model 115796016587872, `Art/build/GuardGun.py`. Its length (1.36) and the shifted `Grip` keep the grip inside the bigger guards' hands.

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
- **To check from 2026-12-28:** the same console message for 99469882280707, seen in Play right after the guard gun went in, so probably its texture pack (not confirmed), and for 137813754816378 and 121884475073377, probably the jogger's and the baton's. The chef's is 101672565514573 (confirmed). All of them draw correctly.

## Next

1. No model is assigned to this session now. All five customers for version 2 are in the place; ask the creator or Ideas & Docs what comes next.
2. For version 2, relayed by Ideas & Docs (2026-12-26): 3D Modeling 1 takes the other customers. The creator's guard gun picture is approved (entry 150). Coding reports (2026-12-26): approved customers go in the folder `ServerStorage.Characters.Customers`, built like the staff models; the code uses everyone in that folder in turn. Scared customers crouch with their hands on their head, by code, so keep the standard R15 joints and attachments, and test that pose before showing them. A stiff long coat needs the number attribute `CrouchDrop` (old lady 0.15).
3. Rules for the next humans: arms 12 degrees out from straight down unless the body is in the way, joints unrotated (agreed with Coding), so shared animations look alike. Bank staff stand directly in `ServerStorage.Characters`, like the teller and the clerk. After placing one, check the clips in Play, hands and feet.
4. Small fault left on the tall guard: at one wrist a few faces share texture space (194 of 2048 x 2048 texels). Nobody has seen it in the game; fix it if he is ever baked again.

## Traps found

- **A script that sent `/star` with `SendAsync` hung** in `execute_luau` until the timeout. With the call in `task.spawn` it worked.
- **Measure a held prop against the hand too.** Leaving out the points near the hand hid that the baton's end went into an ear.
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
