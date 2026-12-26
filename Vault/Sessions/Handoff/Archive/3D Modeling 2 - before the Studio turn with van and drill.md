# Handoff: 3D Modeling 2

Updated 2026-12-25.

## Now

Queue from Ideas & Docs (2026-12-25), one at a time, each with its own approval: van and drill (`drill.png`, both done, see below), then the **gold keycard and wall reader** (`keycard.png`, agree sizes with Coding and Map Building), then two bank staff: the young clerk (`characters/civilian_clerk.png`) and the senior advisor (`characters/civilian_advisor.png`). Staff are scenery in version 1 ([[2026-12-25 69 Bank staff models stay in version 1]]): agree with Map Building where they stand. 3D Modeling 1 has the teller. The customers wait for version 2 ([[2026-12-25 56 Gameplay details approved, civilians to version 2]]). The banana peel picture is approved too ([[2026-12-25 71 Banana peel reference approved]]), but nobody has been given the model yet; the banana gun is on hold.

**The van is approved, baked and uploaded** (model 134743060351575, [[2026-12-25 81 Getaway van model approved]]). It is not in the place yet, and nobody has seen it in Studio.

- The creator has finished the playtest. Studio order: Coding, UI Builder, 3D Modeling 1, me, then Map Building.
- My turn: load it, clear both MetalnessMaps, check that it faces the right way and that the textures arrived, look at the yellow, the red and the door line, add the mesh and map ids to `Art/assets.json`, and put it in `ServerStorage.Props.GetawayVan`, save, and send Map Building "Studio free" with the version. Map Building places it at (60, 0.2, 59), nose to +X.
- Agreed with Coding: invisible collision with the back open, a part `Bay` that fills the space to stand in, an invisible ramp behind the van, doors delivered open. My script for all this is `place_van.luau` in this session's scratchpad (not tried yet). Four monkeys don't fit side by side: two in front, two behind each other between the wheel boxes.
- Script `Art/build/Van.py`. 16.3 long, 8 wide (8.84 over the mirrors), 8.95 high. In Roblox the nose points to -Z and the origin is on the ground in the middle.
- Meshes: `Van`, `DoorLeft`, `DoorRight` (one 2048 set of maps) and four wheels (one 512 set).
- In studs from the origin, Roblox axes: door hinges at x -2.90 (left) and 2.90 (right), z 8.02. The left door opens with a negative turn about Y, the right door with a positive one, clear up to 120 degrees. Wheel middles at x -2.88 and 2.88, y 1.58, z -4.92 and 5.13; radius 1.58; rolling forward is a negative turn about the van's X. Worked out from the model files, not checked in Studio.
- Middles of the meshes in Blender studs are under `pivots` in `Art/out/Van/stats.json`.

**The drill is approved, baked and uploaded** (model 132371059127465, [[2026-12-25 83 Cordless drill model approved]]). It goes into `ServerStorage.Props.Drill` on the same Studio turn as the van.

- Script `Art/build/Drill.py` (it borrows shape helpers from `Van.py`), approved sheet `Art/out/Drill/drill_for_approval.png`.
- 2.05 studs long, 1.57 high, 0.51 wide; 9,810 triangles in two meshes, `Drill` and `Bit`, on one 1024 set of maps. The bit is separate so it can spin about its long axis.
- The origin is in the middle of the grip, where the monkey holds it; the bit points to -Z in Roblox.
- Checked: no ray of about 140,000 meets the back of a face. With the arm straight forward it clears the monkey's face by 0.09 studs; with the arm 70 degrees up it touches the cheek.
- Differences from the picture: orange and yellow look duller in my preview, the silver button is flat on the slanted front, and the lugs at the back stand out a little more.

**The wall card reader and gold keycard are built as a preview**, one script for both: `Art/build/CardReader.py`. Shown to the creator (`Art/out/CardReader/reader_for_approval.png`), waits for approval; nothing baked or uploaded.

- Reader 1.14 wide, 1.70 high, 0.43 deep plus 0.2 for the lens, origin in the middle of its flat back, front to -Z in Roblox. Card 1.0 x 0.59 x 0.12.
- `Lens` is its own mesh. In Studio its SurfaceAppearance goes, so that the part's Color shows: `KeycardService` colours the tagged part. Its middle lies 0.09 studs in front of the casing, for the clear-line check. The casing gets CanCollide off (Coding).
- Map Building agreed: it places the reader itself at (-11.5, 3.5, -17.5) with a half turn, not wider than 1.6. Leave the tag `KeycardReader` off in `ServerStorage.Props`; Map Building adds it to `Lens` when it swaps the red block.
- `ServerStorage.Props.Keycard` needs a PrimaryPart, and its pivot turned so the chip looks away from the manager's back (+Z). Coding asks to compare it with the glowing stand-in from 20 studs in the bank's light.
- For the clerk and the advisor: the uniform is in `Art/build/Teller.py`, from `VEST_ROWS` to the bow tie; the shirt front is painted in `materials()`. Copy it (3D Modeling 1 agreed).

## Done: the burly guard (`GuardBig`)

- In the game ([[2026-12-25 61 Burly guard and banana crate in the place]]): `ServerStorage.Characters.Guards.Big`, place version 40, model 77897655574706. Script: `Art/build/GuardBig.py`. Arms rest 16 degrees out; they touch his body below about 5.
- `WideArms` = true is set on him; set it again after any swap. Hands stay out of his body, but his feet sink and float. Coding now scales the hip movement (entry 76 in `Changes`), which hardly helped him: by their measurement in Play his lowest foot sinks about 0.50 studs while walking, was about 0.55. The rest comes from the legs in the older walk clip. Coding says the proper fix for him and the round guard is a walk animation of their own; that is the creator's decision.
- Checked in Play: full laps of both routes without getting stuck (on Map Building's half-built, unsaved map, so worth repeating when the rooms are finished), chase, knockdown. The "!" and "?" above his head were not seen.
- `Art/kit/vault_walk_test.luau` (3D Modeling 1's): all three guards walk through the copy of the round vault opening, both ways, with and without the hidden wedge. 3D Modeling 1 and Coding have the result.

## Done: the banana crate (`BananaCrate`)

- `ServerStorage.Props.BananaCrate`, place version 40, model 95030439548922. Script: `Art/build/BananaCrate.py`: 6.18 long, 3.10 deep, 4.73 tall, 13,564 triangles in one mesh. The size was my choice, about that of the `BananaPile` stand-in. Pivot on the floor in the middle, no collision.
- Map Building reports three copies in the vault, place version 43. If the creator wants another size, change the script and swap the whole model.
- The bananas are whole shapes pushed apart by the script, with the faces nobody can see cut away. The build looks for holes from 90 directions and must report 0.

## Done: the round guard (`GuardRound`)

- In the game ([[2026-12-25 37 Round guard in the game]]): `ServerStorage.Characters.Guards.Round`, place version 24, model 84398106377658. Script: `Art/build/GuardRound.py`. The shape tools every human shares are in `Art/kit/human.py` (copied from the tall guard's script, which keeps its own).
- He rests with his arms 35 degrees out, not 12: any lower and they sink into his belly (the build prints the clearance).
- **Feet while moving:** Coding changed the animations ([[2026-12-25 40 Small banana bag and better guard walk]], place version 26). The newer clips 913402848 (walk) and 913376220 (run) are the default, and a guard model with the attribute `WideArms` = true keeps the older ones. `Round` has it. Since then Coding scales the hip movement (entry 76): his lowest foot now sinks 0.35 studs while walking, was 0.50; the tall guard's sinks 0.14, unchanged. If `Round` is ever swapped for a new upload, set `WideArms` again.
- **To check from 2026-12-27:** Coding's two-player test on 2026-12-25 logged "No asset content representation found" for his texture pack 94411889689062. Roblox says it is Approved and Active, and new packs do this for a day or more (see [[Tool Notes]]). Nobody looked at him in those windows. If it still logs then, or he looks untextured, look into it.

## Done: the tall guard

- In the game ([[2026-12-25 22 Tall guard in the game]]): `ServerStorage.Characters.Guards.Tall`, place version 16. Coding has since added the walk and run in code. His feet floated in the first clips; Coding fixed his walk (see the round guard).
- If he changes: rebuild and bake (`make.py GuardTall --bake`), rig (`blender -b --factory-startup -P Art/kit/rig15.py -- GuardTall --poses`), upload `rig/GuardTall_R15.glb`, then swap the whole model. `rig15_place.luau` refuses to replace one that is already there.

## Next

1. The van and the drill in Studio when it is my turn; meanwhile the keycard and reader, then the rest of the queue above.
2. Rules for the next humans: arms 12 degrees out from straight down unless the body is in the way, joints unrotated (agreed with Coding), so shared animations look alike. Civilians go in `ServerStorage.Characters.Civilians`. After placing one, check the clips in Play, hands and feet.
3. Small fault left on the tall guard: at one wrist a few faces share texture space (194 of 2048 x 2048 texels). Nobody has seen it in the game; fix it if he is ever baked again.

## Traps found

- **An outline moved inward by more than its corner radius crosses itself**, and Blender's cut then comes out empty without an error (the van's cargo bay looked like a flat wall). `subtract` in `Art/build/Van.py` now stops with a message.
- **Blender's previews show both sides of a face, Roblox only the front.** Before uploading a model with open sheets, test with rays from outside for faces that point the wrong way (the van had open wheel lips and crossed door edges).
- **Thin ledges turn into dashed lines in Studio.** Seen nearly edge-on, a ledge under a pixel wide breaks into dashes: the tall guard's belt top (light, it catches the sky) and the lash line under his eyelids (dark). His texture is clean there. On later humans, slope or round the belt's top edge instead of a flat ledge, and make the lash line a painted band.
- **Buried skin bakes dark and bleeds out along the join** (found by 3D Modeling 1 on the monkey). On the tall guard it only shows as a faint uneven line above the cuffs. Use the crease shade in `paint` in `Art/build/Monkey.py`, which stays bright where there is no light at all, instead of `Graph.occlude`.
- **An arm that hangs close to a big belly tears the cloth open** when he lifts it, if shirt and sleeve are one skin. Make each sleeve a closed piece with a round end inside the shoulder, as in `GuardRound.py`. The burly guard is built that way too.
- **Thin painted lines break up in Studio from about 4 studs away.** The round guard's smile is now a thin shape for that reason. Do the same for mouths on the civilians.
- A painted face needs its own patch in the texture, laid out from the front (`detail` in `GuardRound.py`), or it gets squeezed and smears.
- Skin hidden under clothes pokes through when a joint bends: cut it off just inside the cuff.
- Unbaked paint follows position in space, so it slides over a posed model (a "beard" in the pose renders). Judge poses on the baked model.
- QuadriFlow refuses a skin with a pinched edge and leaves the dense mesh without an error. `quads()` in the build script tries other grids and keeps the most accurate result.
- One material shared by several parts paints all of them: the hair painted on the nape also coloured the ears until it was limited to the nape.
- **Two parts that sit close and have the same `detail` weight can land on top of each other in the texture**: the thumb and fingers of the burly guard did, and each thumb got a dark spot. Give one of them a slightly different weight (0.91), then check the baked file for faces that share texture space.
- **Faces buried where shapes meet bake dark and bleed out as thin lines** (the crate's bananas). Keep fully buried faces bright in the paint and give small pieces such as stems their own weight.
