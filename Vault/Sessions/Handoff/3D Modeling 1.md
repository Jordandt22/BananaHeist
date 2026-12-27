# Handoff: 3D Modeling 1

Updated 2026-12-26.

**Studio order (2026-12-26):** this session finished at version 113 (tourist) and told Coding and 3D Modeling 2 that Studio is free.

**Studio pitfalls:**
- The importer turns every GLB half round about Y: glTF (x, y, z) arrives as (-x, y, -z).
- `CollisionFidelity` only sticks when it is set after the part is in the place.
- `TextChannel:SendAsync("/bag")` from `execute_luau` runs the command but never returns: put it in `task.spawn`.
- The game's walk clip lifts the thighs far higher than the `walk` pose of `rig15.py`. Try new characters on the real clips in Play.

## The tourist (`Tourist`): in the place, version 113 ([[2026-12-26 156 Tourist approved and in the place]])

- Script `Art/build/Tourist.py`, 5.04 studs to the top of his hat, 25,386 triangles, one 1024 texture set. Rigged model: `Art/out/Tourist/rig/Tourist_R15.glb`. The sheet the creator approved: `Art/out/Tourist/look_for_approval.png`.
- `ServerStorage.Characters.Customers.Tourist`, model 73483983391056, with `WideArms` and without `CrouchDrop`. The first upload, 93840750556344, is not used: see the next line.
- **The older walk and run clips tilt the head back up to 23 degrees against the chest, and 8 sideways.** `Art/kit/clips.json` has no head angles, so no Blender test saw it: in Play you looked through his neck. His neck and the shirt under his chin now stay whole, and the walk and run poses in his script tilt the head. Do the same for every character with `WideArms`.
- He needs `WideArms`: with the newer clips his hands go up to 0.25 studs into his belly (13 of 16 walk frames), with the older ones never (0 of 31).
- Shirt and sleeves stay whole under each other: trimming the hidden faces left black holes when an arm lifted.
- Skin under sleeves, collar and shorts gets little painted shadow (`slides` in `materials()`): the cloth slides over it, and the shadow showed as an orange edge in Play.
- The bend at his waist is spread over the whole belly. A sharp one squashed the lower flowers when he leaned forward.
- Coding reports, through 3D Modeling 2 (2026-12-26, one player in Play, after entry 156): knocked out with three hits, he lies flat on the floor and looks right, no script errors. Still not tested: two players, a phone.
- For the next bake: specks of shirt show through the skin in his collar when his head tilts back (from about 4 studs away, not from 9). `Chest` lies only 0.005 studs off the shirt; lift its upper rows more.
- Tip from 3D Modeling 2 (pastry chef, not tried here): a tight corner between jaw and neck shows a zigzag of hard edges when the head tips back, because of the 50 degree edge rule. A blend of 0.24 between skull and neck was smooth; the tourist has 0.03.
- Not told to Map Building yet, that session was closed: hiding spots 1 to 5 are 3.0 studs apart, and his raised hand goes into the hand of the customer beside him. About 3.6 would clear it.
- His texture pack is 137432019868072 (made 2026-12-26 at about 12:17 UTC); it printed "No asset content representation found" in Play, and he looked right.
- Unbaked pose pictures from `rig15.py` let painted patterns slip over the cloth, because the paint reads the posed position. The sheet's pose pictures were made with the paint held to the resting shape; the baked model does not have this.

## Next: the banana peel (`BananaPeel`): previews made, waiting for the creator's approval

- Asked for by Ideas & Docs and Coding on 2026-12-26, after the tourist. The creator approved its rules ([[2026-12-26 143 Banana peel rules approved]]) and its picture, `Reference Images/map/banana_peel.png`; the 3D look still needs the usual previews and the creator's approval.
- What Coding needs: a Model at `ServerStorage.Props.BananaPeel` with a PrimaryPart as high as the whole peel, pivot in its middle, up along +Y, about 2.2 studs wide ([[Technical Architecture]], "Swapping in the real banana peel"). The code turns collisions off. Until then the game shows a plain yellow cross.
- In Play: `/peel` gives 2 new ones, key 2 drops one. Coding says a heist will soon start only when everyone is ready; `/go` starts it at once.
- Model `Art/build/BananaPeel.py`, not baked, not uploaded, nothing in Studio. Sheet for the creator: `Art/out/BananaPeel/approval.png`, sent 2026-12-26. One mesh, 3,310 triangles, 2.2 x 2.2 x 1.02 studs, one 512 texture set. `holes.py --unbaked`: 0 see-through looks, also close to the stem.
- One difference from the drawing, on purpose: the end of every petal is cream. The drawing shows that in three views, but its side view has the petal facing the viewer yellow down to the floor.
- After a yes: ask 3D Modeling 2 for the bake turn, bake, `uvcheck.py`, upload, place, Play test, records, tell Coding.

## The businessman (`Businessman`): in the place, version 102 ([[2026-12-26 140 Businessman approved and in the place]])

- Script `Art/build/Businessman.py`, 5.71 studs tall, 23,631 triangles, one 1024 texture set. Rigged model: `Art/out/Businessman/rig/Businessman_R15.glb`. The sheet the creator approved: `Art/out/Businessman/look_for_approval.png`.
- `ServerStorage.Characters.Customers.Businessman`, model 78375127148880. No `WideArms`, no `CrouchDrop`: his short jacket bends at the waist, and `CrouchDrop` would switch on the stiff-coat pose.
- The colours are the picture's own values; in the lobby they look like the picture. Blender's preview looks paler.
- Crouching scared, his soles are 0.108 studs in the floor (jogger 0.009 in, old lady 0.024 above). `CivilianPoseController` takes the drop from the leg lengths, as if hip, knee and ankle were in one line. Coding reports this fixed (2026-12-26, after version 102): businessman and jogger 0.000, old lady still 0.024 above. Not looked at by this session. Nothing to change on the model.
- `clipcheck.py` picks the biggest piece as "the coat", which on him is the trousers: its shoe and leg numbers mean nothing for him. The jacket is the piece from z 2.12 to 3.54.
- Eyes: a soft dent for each eye. A hard socket folds in QuadriFlow.
- His texture pack is 119053384093874 (made 2026-12-26 at 11:04 UTC); it printed "No asset content representation found" in Play, and he looked right.

## The old lady (`OldLady`): in the place, version 87 ([[2026-12-26 119 Old lady in the place]])

- First of the version 2 customers. Split with 3D Modeling 2, as Ideas & Docs suggested: this session takes the old lady, businessman and tourist; 3D Modeling 2 the jogger and chef after the senior advisor.
- Script `Art/build/OldLady.py`, 4.6 studs to the top of her hat, 24,648 triangles, one 1024 texture set. Rigged model: `Art/out/OldLady/rig/OldLady_R15.glb`. The sheet the creator approved: `Art/out/OldLady/look_for_approval.png`.
- `ServerStorage.Characters.Customers.OldLady`, model 115537580649535, attribute `CrouchDrop` 0.15. Each model in that folder is used in turn.
- Her pink (`#ea6079`) matches the picture under the lobby lamps. Outdoors it turns magenta; a warmer pink that is right outdoors turns salmon in the lobby. **Match customers' colours in the lobby**, on balls in a `TEMP_` folder at about (0, 3.5, 27).
- A painted shadow under a sleeve stays on the coat as a dark V when the arm lifts. `under_arm` in `materials()` fades it there; the coat's shadow reach is 0.08. Do the same for the businessman and tourist.
- The box around a tilted shoe looks up to 0.2 studs too low. Judge feet on the floor with pictures at floor level.
- Coding reports (2026-12-26, Play): shot, she lies on her back, and she is up again after `/calm`. Coding knows that her hands end beside her head in the stand-in crouch.
- No `WideArms`: she needs the newer clips. With the older ones her shoes come through the coat in 14 of 31 frames, with the newer ones in 2 of 32, by 0.07 studs at most.
- Her hips sit very low and to the front (0.58, y -0.14) for the same reason, and the bit of leg that shows moves with the shoe.
- Her coat is stiff and ends 0.52 studs above the floor. `CrouchDrop` (0.15 on her) limits how far she sinks and also switches on the stiff-coat pose: set it on every model with a long stiff coat. Coding changed this after version 87 and reports that it works in Play.
- Tip from 3D Modeling 2 for bare or thin legs: knee joint at the back of the leg and its weights over a taller band (0.44 studs instead of 0.22) bend cleanly at the run clip's angles.

**New checks in `Art/kit`, a few seconds each, before an upload:** `clipcheck.py` (shoes, legs and hands against a stiff coat in every frame of Roblox's walk and run clips) and `holes.py` (places where you can look inside the model). Made-up poses had missed both faults.

## The banana gun (`BananaGun`): in the place, version 75 ([[2026-12-26 108 Banana gun with a longer barrel and warmer yellow]])

- Script `Art/build/BananaGun.py`, model 116742964207098 (the first one was 93845176412944), 8,410 triangles, 1.58 studs long. Tool `ServerStorage.Props.BananaGun` with the MeshPart `Handle` and the Attachment `Muzzle`.
- Hold: `POINTS["Grip"]` in the script is the spot on `RightGripAttachment`. `Tool.Grip` is that spot in Roblox axes (-x, z, y) minus the place where the importer put the mesh; it needs no rotation, the muzzle already points to -Z.
- `Art/kit/in_hand.py` renders any held item in the monkey's right hand (renders only).
- While the gun is out, the monkey turns with the camera. To see it from all sides in Play, copy its parts (anchored, joints removed) to an empty spot. Such copies show small tears at the joints that the live monkey does not have.
- The orange barrel is 0.08 studs longer than in the picture (`LONGER` in the script), and the four yellow paints have their green times 0.85, because the game's light makes yellow greener. To try a colour in the game first, set `SurfaceAppearance.Color` on temporary copies. When the model's length changes, the middle of the `Handle` moves: `Tool.Grip` is (0.16, -0.02, 0.05) and `Muzzle` (0, 0.5706, -1.2220), each minus the position of the imported mesh.
- Coding tested it on guards and the manager and levelled the arm in the crouch ([[2026-12-26 104 Real banana gun tested, held level when crouching]]).
- The banana peel moved to version 2 ([[2026-12-26 97 Drill, peel and star system to version 2]]) and is back in this queue, see "Next" above.

## The bank teller (`Teller`): in the place, version 63 ([[2026-12-25 90 Bank teller in the place]])

- Script `Art/build/Teller.py`, 22,038 triangles, one 1024 texture set, rig in `Art/out/Teller/rig/`. Look approved 2026-12-25. Model 102785112746196; 127627502034177 is the first upload and must not be used.
- `ServerStorage.Characters.Teller`, `WideArms` on. Walk and run tested in Play. No code places her in the bank yet: Coding does that when the creator asks for her, and then includes her in `GuardFeetController`.
- Her hip joints sit low on purpose (1.05): the skirt is stiff, and longer thighs push the knees through it. The poses `step` and `run` in her `RIG` test this. The leg angles of the game's clips are in the change entry.
- The upper sleeve turns as a whole with the arm. Holding its armhole end still was tried: it twists into folds.
- The young clerk and senior advisor (3D Modeling 2) wear the same waistcoat, collar, bow tie, buttons and badge: the code is in this script, `VEST_ROWS` down to the bow tie. 3D Modeling 2 knows.
- `refine()` in the script halves the quads along a line where two shapes meet (her parting). Use it when such a line zigzags.

## The loot bag (`LootBag`): in the place, version 59 ([[2026-12-25 86 Loot bag in the place, vault door and frame stored]])

- Script `Art/build/LootBag.py`, 1.69 wide, 0.70 high, 0.58 deep, 5,376 triangles, one 512 texture. Model 138527689316506.
- `ServerStorage.Props.BananaBag`: one mesh `Bag` as PrimaryPart, its `PivotOffset` turned half round so the pocket faces out. The pivot must stay in the exact middle of the mesh.

## The bank manager (`Manager`): in the place, version 49 ([[2026-12-25 77 Bank manager in the place]])

- Look approved 2026-12-25. Uploaded: model 122864930890747, approved and active (`Art/assets.json`). Script `Art/build/Manager.py`, 20,869 triangles, one 1024 texture set, rig in `Art/out/Manager/rig/`.
- Coding reports (2026-12-25, Play, version 50): he follows his route without errors, and the keycard shows on his back. His lowest foot goes from 0.50 studs under the floor to 0.25 above it, usually 0.05 under, about like the big guard. Coding raises his hands-up pose itself.
- Since version 59 `UpperTorso` has a `BodyBackAttachment` at (0, 3.20, 0.62) from his feet. Every character that carries something needs this point. Seen in Play: the card sits on the jacket, and his arms stay clear of it.
- He has the attribute `WideArms` = true like the round guard: his arms rest 33 degrees out, and the jacket is in the way of anything lower.
- The hair is closed locks (`bundle`) and one open strand (`strand`), not a distance field: QuadriFlow kept failing on thin locks.
- **New check before an upload:** `py -3 Art/kit/uvcheck.py <file.glb>` lists triangles that share texels, so one paints over the other. It found the mark on his trousers. A part gets a patch of its own when `detail` gives it a weight of its own.

## The round vault door and its frame: in the bank, version 62 ([[2026-12-25 89 Round vault door and van placed]])

- Map Building reports (2026-12-25): both are placed, the door swings without touching anything but its frame, opens in Play with the real card code, and a monkey walked in and out. No model change needed. Coding reports that the real door works in a full heist, with guards and a full bag ([[2026-12-25 91 Round vault door tested, guards restart on their routes]]).
- `Bank.Vault.SillRamp` is Map Building's invisible ramp (z -17.1 to -20.6): guards found no path over the vault side of the sill. Leave it there.
- Uploaded 2026-12-25: `VaultDoor` 113667866333685, `VaultFrame` 82619344651216, both approved and active. IDs in `Art/assets.json`, with the mesh and map IDs.
- Guards fit: `Art/kit/vault_walk_test.luau` was run in Play twice, and all paths were found both ways (5 of 5). Coding reports it for the tall and round guards, 3D Modeling 2 for the big, tall and round ones (12 of 12 walks, about 2 seconds each). No hidden wedge needed. It uses a copy of the opening made of blocks, without the door. Not tested: the real models, players, a carried bag, the opening in its real place.
- Tried in the real opening in Edit on 2026-12-25 and removed again: gold and steel match the trim, and the swing (steps of 5 degrees) only touches the wall that gets cut. The upload loads as `Door > Door_Node > Door` and `Door > Wheel_Node > Wheel`: put both parts directly under the Model when placing it, clear the MetalnessMap.
- Files: `Art/build/VaultDoor.py` (door and wheel), `Art/build/VaultFrame.py` (ring, sill with ramp, lip the door closes into). `Art/kit/vault_scene.py` renders both together and tests the swing (`--test` for the test only).
- Size: door 13.4 studs across, way through 8.1 wide at the sill and 11.5 high, sill 1.6 above the floor. It grew from 11.2 so guards fit. Map Building has reserved the space in [[Map Plan]].
- Checked in Blender, every 3 degrees from shut to folded back (180): the door never touches the frame or floor.
- Agreed with Coding: a Model tagged `VaultDoor` with the pivot on the hinge pin (`POINTS` in `VaultDoor.py`), `SwingDegrees = -180`, parts `Door` (PrimaryPart) and `Wheel`. The wheel turns by multiples of 60 degrees. The frame is a separate model with a real hole in its collision. **Don't put the door in the place before Coding's swing code is in:** today's code slides it sideways. Map Building reports (2026-12-25) that the creator said yes to the swing and that Coding has the brief. I sent Coding the exact numbers in [[Map Plan]].
- Map Building cuts the wall hole and moves the card reader when the door goes in.
- Coding reports (2026-12-25) that the swing code is in the game and works in Play with a stand-in: wheel 360 degrees, then the door -180 about the pivot. All parts must be anchored. The door's own middle is at (-21, 7.84, -19.12) shut and (-8.4, 7.84, -20.7) open; the middle of the `Door` part's box is another point: (-20.76, 7.84, -19.63) shut, (-8.64, 7.84, -20.19) open.
- From Coding, to check on the stored model: the code turns the door about the Model's pivot, which comes from the PrimaryPart's `PivotOffset` (once placed, `VaultDoor:GetPivot().Position` must be (-14.70, 7.84, -19.91)). It spins `Wheel` about that part's own middle and Z axis; in the GLB the middle of the wheel's box is exactly on the axle. CanCollide must be on for the parts that block people before the tag is added.
- **Stored in `ServerStorage.Props` (version 59), standing where they belong**, as agreed with Map Building. Door pivot (-14.70, 7.84, -19.91), frame pivot (-21, 7.84, -19.12), no rotation: the importer's half turn is in the pivots. `SwingDegrees` = -180, no `VaultDoor` tag. Collision: door and wheel `Hull`, frame `PreciseConvexDecomposition`. Map Building cuts the wall, moves the reader (the ring covers its lower left corner), places both, tags the door and removes the stand-in.
- The ring reaches 8.28 from the middle at both wall faces (z -17.5 and -18.56), measured on the GLB. It stands out only 0.20 from the vault wall, so that wall must not get thicker.

**Queue (from Ideas & Docs, 2026-12-25):** the bank teller was the last model. The getaway van, young clerk and senior advisor are with 3D Modeling 2. The customers moved to version 2 ([[2026-12-25 56 Gameplay details approved, civilians to version 2]]).

## Done: the player monkey ([[2026-12-25 28 Monkey in the place]])

- `ServerStorage.Characters.Monkey`, place version 20. Look approved by the creator on 2026-12-25. IDs in `Art/assets.json`.
- **Everyone plays as it** ([[2026-12-25 42 Everyone plays as the monkey]]). The server copies this model when it starts, so replacing it under the same name updates every player. Not tested: holding a tool.
- **To check from 2026-12-27:** Coding's two-player windows print "No asset content representation found" for 70575566979635 (the monkey's texture pack) and 79411171421553 (the bandana's). Both are approved, active and set on the stored parts. New packs do this for a day or more and the parts still draw (see [[Tool Notes]]). If it still prints then, or something looks untextured, look into it. The old lady's pack is 137854581507442 (uploaded 2026-12-26 at 09:36 UTC; she looked right in Play). The same message came on 2026-12-26 for 74009404428569, a texture pack made at 08:36 UTC, so probably the new banana gun's; the gun looked right in Play.
- **Banana bag:** Coding reports (2026-12-25) that the creator chose "Small bag on back". Stand-in: 1.8 wide, 0.7 high, 1.3 deep, centred on `BodyBackAttachment`; the code tips `Tail1` down 60 degrees while it is carried. Coding reports that it works in Play.
  - A real bag must stay within that size: `ServerStorage.Props.BananaBag`, a Model whose PrimaryPart is as large as the whole bag (the code uses its depth to rest it against the back). The creator approved the [black duffle reference](../../Reference%20Images/map/loot_bag.png). Keep the front zip facing out and both bands flat against the wearer. Use the front proportions and include both handles and banana tips in the height limit. Check head and tail clearance on the moving rig. See [[2026-12-25 59 Black duffle loot bag reference approved]].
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

- Version 1 models given to this session are all in the place (version 75), the old lady (version 87) and the businessman (version 102). Next: the tourist, with its own preview and approval. The guard baton and the jogger are done, and the pastry chef is with 3D Modeling 2.
- Guard baton and guard gun, now realistic ([[2026-12-26 111 Guard weapons are realistic]]): **not to be modelled until the creator approves a reference picture.** Coding says they then go to `ServerStorage.Props.GuardBaton` and `ServerStorage.Props.GuardGun`, each a Model with a PrimaryPart, without a code change; size, grip and directions are in Technical Architecture, "Swapping in the real baton and guard gun".
- The young clerk is in the place (3D Modeling 2, version 74). 3D Modeling 2 reports (2026-12-26) that the creator gave it the go-ahead for the senior advisor, to start after the creator's playtest. She is not for this session.

## Traps found

- `ds.join` drops the material slots of parts without materials: give every part its materials before joining.
- Flat soles at exactly the same height flicker and bake dark: give each its own height (0.004 studs apart is enough).
- Crease shading on overlapping shapes baked dark, jagged lines where they meet. The shade in `paint` stays bright where there is no light at all.
- Two colours in one texture patch give a stepped edge: `detail` gives each material its own patches.
- An extra skinned mesh is imported with no joint, and it and its first bone sit too low by the root's height. `rig15_place.luau` fixes both.
- Meshes take a few seconds to load in Studio: a picture taken at once shows broken shapes.
- Studio's daylight is bluish: pink turns lilac and yellow greenish. Pick tints from Studio pictures, not from Blender renders.
- 3D Modeling 2 also runs headless Blender: check that no `blender.exe` is running before each build. Two waiting sessions can start in the same second, so check again right after starting and let one stop.
