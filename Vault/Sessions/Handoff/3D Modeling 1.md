# Handoff: 3D Modeling 1

Updated 2026-12-27, after the bow tie went into the place. The full older text is in [[3D Modeling 1 - before the version 3 sessions]].

## Current state

- **The shop's boots and white sneakers are in the place**, versions 158 and 163 ([[2026-12-26 254 Black boots in the place]], [[2026-12-27 259 White sneakers in the place]], with what was and was not tested). Each script makes `LeftFoot` and mirrors it to `RightFoot`; both share the left one's maps. Shaped round the 4 stud monkey, scaled by 1.2 in the place.
    - `Art/kit/shoe_fit.py` (shoes) and `neck_fit.py` (neckwear) check a model on the walking, running and crouching monkey (`posed.py`).
- **The shop's purple bow tie is in the place**, version 166 ([[2026-12-27 264 Purple bow tie in the place]], with the tests). Its band is laid tight round the 4 stud monkey's neck and over the duffle's strap: a new monkey or strap needs new `BAND` numbers in `BowTie.py`.
- **The banana bazooka is in the place**, version 148 ([[2026-12-26 243 Bazooka in the place]], with what was and was not tested). The creator chose the extra-thick one, `THICK` 2.1 in `BananaBazooka.py`.
    - Two meshes with their own maps: `BananaBazooka` (launcher, 9,180 triangles, hollow at both ends) and `Rocket` (3,162, with the rod that hides in the tube). To rescale, change `LENGTH`; `THICK` (1 is the picture) makes tube and rocket fatter, the back opening and the grips less.
    - All parts: Anchored, CanCollide, CanQuery, CanTouch off, Massless on. No attributes. `Muzzle` looks forward, `BackBlast` backward; `LeftGrip` is where a left palm would go. `Tool.Grip` is the trigger grip seen from `Handle`. All of it comes from `points` and `pivots` in `stats.json`: a new bake moves them.
    - Holding pose, one hand, in Coding's `BazookaPose.luau`: tube middle 0.97 studs right, 2.64 above the feet, grip 0.9 ahead; the arm's angles are in that file. Free of the head by 0.10. Another thickness needs other angles.
    - Coding checked it in the game afterwards: entry 244.
- **The monkey is 4.8 studs in the place**, version 124 ([[2026-12-26 211 Monkey at 4.8 studs in the place]], with what was and was not tested).
- **The 4 stud duffle, full and empty, is in the place**, version 137 ([[2026-12-26 233 Duffles in the place]], with what was and was not tested). `LootBag.py` makes `LootBag` and `Strap`; `LootBagEmpty.py` runs it with the cloth slumped.
    - Both bags hang from the same two rings, so one strap fits both. `worn()` gives the place on the monkey, `Art/kit/duffle_place.py` prints it for Roblox. The strap is laid on the monkey's chest: a new monkey or a new carry needs a new strap.
    - Crouching, the head is up to 0.24 studs in the bag; running, a heel 0.12 in the empty one. Neither shows.
- Every other model given to this session is approved, uploaded and in the place.
- Studio and the bake turn are free: no playtest and no Blender of this session is running.
- **Newer than commit cc1aac3, so not committed yet:** this handoff, `Art/assets.json`, my entries 165, 211, 233, 243, 254, 259 and 264, the scripts, crops, `Art/out/` folders and `Maps/` pictures of peel, duffles, bazooka, boots, sneakers and bow tie, and in `Art/kit/` `duffle_place.py`, `shoe_fit.py`, `neck_fit.py`, `posed.py` and `fill_empty.py`. Commit or push only when the creator asks.

## My models

Mesh and texture IDs are in `Art/assets.json`, build scripts in `Art/build/`. Paths are under `ServerStorage`. Attributes were read from the place on 2026-12-26; they are lost when a model is swapped, so set them again.

| Model | Where | Model ID | Script | Remember |
|---|---|---|---|---|
| Player monkey | `Characters.Monkey` | 121479088061521 | `Monkey.py` | Everyone plays as it; the server copies it when it starts. Swapping it removes the bandana: move that over. Entries 28, 42 |
| Bandana | `Characters.Monkey.Bandana` | 105759085970513 | `Bandana.py` | Welded to `Head` at (0.0002, 3.1596, 0.2983) with the monkey at the origin; Coding colours it per player. Entry 44 |
| Bank manager | `Characters.Manager` | 122864930890747 | `Manager.py` | `WideArms`; `BodyBackAttachment` on `UpperTorso` holds the keycard. Entry 77 |
| Bank teller | `Characters.Teller` | 102785112746196 | `Teller.py` | `WideArms`; hips low (1.05) because the skirt is stiff. Don't use 127627502034177. Entry 90 |
| Old lady | `Characters.Customers.OldLady` | 115537580649535 | `OldLady.py` | `CrouchDrop` 0.15 (stiff long coat), no `WideArms`. Entry 119 |
| Businessman | `Characters.Customers.Businessman` | 78375127148880 | `Businessman.py` | No `WideArms`, no `CrouchDrop`. Entry 140 |
| Tourist | `Characters.Customers.Tourist` | 73483983391056 | `Tourist.py` | `WideArms`. Don't use 93840750556344 (open neck). Entry 156 |
| Loot bag, full and empty | `Props.BananaBag`, `Props.EmptyBag` | 73117750196113, 132918556241453 | `LootBag.py`, `LootBagEmpty.py` | PrimaryPart `Bag` with `WornSpot`, and `Strap` (the full model's, in both). `WornSpot` is the monkey's `BodyBackAttachment` seen from `Bag`. Entry 233 |
| Banana gun | `Props.BananaGun` | 116742964207098 | `BananaGun.py` | A Tool: `Handle`, `Muzzle`, `Grip`. A new length moves all three. Entry 108 |
| Banana bazooka | `Props.BananaBazooka` | 134551094920115 | `BananaBazooka.py` | A Tool: `Handle` and `Rocket`, see above. Entry 243 |
| Black boots | `ReplicatedStorage.Cosmetics.Boots` | 76040725277555 | `Boots.py` | `LeftFoot` and `RightFoot`, each with an Attachment `Body` at the middle of the foot part. Entry 254 |
| White sneakers | `ReplicatedStorage.Cosmetics.Sneakers` | 101390775508793 | `Sneakers.py` | Like the boots. Entry 259 |
| Purple bow tie | `ReplicatedStorage.Cosmetics.BowTie` | 139958858354469 | `BowTie.py` | One part, `UpperTorso`, with `Body`. Entry 264 |
| Banana peel | `Props.BananaPeel` | 98038434182777 | `BananaPeel.py` | PrimaryPart `Peel`, pivot in its middle. Entry 165 |
| Vault door, frame | `Props.VaultDoor`, `Props.VaultFrame`; copies in the bank | 113667866333685, 82619344651216 | `VaultDoor.py`, `VaultFrame.py` | Pivot on the hinge pin (-14.70, 7.84, -19.91), `SwingDegrees` -180. Leave Map Building's `SillRamp`: guards need it. Entries 86, 89 |

## Outstanding

- **Not tested:** the peel and the tourist with two players or on a phone; the peel on stairs or against a wall; the duffle with two players, four riders or on a phone; the bazooka with several players, on a phone, or breaking the counter; boots, sneakers and bow tie with two players, or worn in a heist on a phone.
- **To check from 2026-12-27:** the console message "No asset content representation found". It is usual for new texture packs and fades in a day or two ([[Tool Notes]]). Seen for 70575566979635 (monkey), 79411171421553 (bandana), 137854581507442 (old lady), 74009404428569 (probably the banana gun), 119053384093874 (businessman), 137432019868072 (tourist), 80891170628595 (probably the duffle), 86910751076312 and 120639601364443 (probably the bazooka and its rocket), 94910958555478 (probably the boots), 79835400975644 (probably the sneakers), 124359345193914 (probably the bow tie). All of them drew correctly.
- **Small faults, left as they are:** from about 4 studs away, specks of shirt show on the tourist's neck when his head tilts back; if he is ever baked again, lift the upper rows of `Chest` further off the shirt.
- **Hiding spots** are 3.0 studs apart, so raised arms of neighbours touch. That is Map Building's work, if anyone asks for it; see 3D Modeling 2's handoff.

## Next steps

1. The loot bag's icon (`Art/kit/icons.py`) reads `LootBag.glb`: leave the strap out if it is drawn again.
2. No model is waiting: the gun skins moved to version 5 (entry 262), and 3D Modeling 2 has the gold chain and the icons. Ask the creator what is next.

## Open questions

- None.

## How a model gets into the game

1. Copy the closest script: `LootBag.py` or `BananaPeel.py` for a small prop, `BananaGun.py` for something held, `Tourist.py` for a character with a belly, `Businessman.py` for a slim one, `OldLady.py` for a stiff coat, `Teller.py` for a skirt.
2. Save crops of the picture as `Art/ref/<Name>_<view>.png`, preview with `py -3 Art/kit/make.py <Name>`, two or three rounds, then a sheet for the creator. Bake only after their yes.
3. Before a bake check that no `blender.exe` runs and message 3D Modeling 2; send "bake done" after.
4. Checks: `holes.py` (places where you can look inside), `uvcheck.py` (shared texels), `clipcheck.py` (hands and shoes against the body in the real walk and run clips; it takes the biggest piece for the coat).
5. Characters: `blender -b --factory-startup -P Art/kit/rig15.py -- <Name> --poses`, look at the poses, upload `Art/out/<Name>/rig/<Name>_R15.glb`, then `Art/kit/rig15_place.luau`. It refuses to replace a model that is already there.
6. Upload with `open_cloud_invoke`: POST `/assets/v1/assets`, then GET the operation until it is done. In Studio put the part straight under the Model and clear the MetalnessMap.
7. Tell the others, Play, save the place, write the entry, send "Studio free".

## Traps

**Studio**
- `Model:ScaleTo` also raises the Humanoid's JumpPower and WalkSpeed: set them back to 50 and 16.
- The studio id changes when Studio restarts: ask `list_roblox_studios` first.
- The importer turns every GLB half round: Blender (x, y, z) arrives as (-x, z, y).
- `CollisionFidelity` only sticks when it is set after the part is in the place.
- `TextChannel:SendAsync("/go")` from `execute_luau` never returns: put it in `task.spawn`.
- After moving the player by script, wait a second before doing anything there: the server lags behind. To test a slip: `/go`, stand about 14 studs ahead of a walking guard with your back to him, wait, then key 2.
- Meshes take a few seconds to load: a picture taken at once shows broken shapes.
- Match customers' colours in the lobby, on balls in a `TEMP_` folder at about (0, 3.5, 27). Outdoor light is bluish, and Blender's preview is paler than the game.

**Characters**
- `WideArms` switches to the older clips, which tilt the head back up to 23 degrees. `clips.json` has no head angles, so no Blender test shows it. Keep neck and collar whole under each other, and tilt the head in the script's poses, as `Tourist.py` does.
- Without `WideArms` the newer clips lift the thighs far higher than the `walk` pose of `rig15.py`. Always look in Play.
- Keep skin and cloth whole under each other: trimmed hidden faces leave black holes when a limb moves.
- Painted shadow under cloth that slides, or under an arm, stays as a mark when it moves. Fade it there: `slides` in `Tourist.py`, `under_arm` in `OldLady.py`.
- `CrouchDrop` also switches on the stiff-coat pose: only for long stiff coats.

**Building and baking**
- `rig.json` names its joints `LeftShoulder`, `LeftHip` and so on, `clips.json` names the parts `LeftUpperArm`. Mixed up, nothing moves and every clip test passes: print how far hands and feet travel first.
- A small prop's empty texture space is black and darkens it far away. `Art/kit/fill_empty.py` fills it after the bake.
- `human.quads` left lumps on the peel's petals; rings of quads round the shape (`skin_mesh` in `BananaPeel.py`) did not. Thin hair locks fail in QuadriFlow: `bundle` and `strand` in `Manager.py`.
- `ds.join` drops the slots of parts without materials: give every part its materials first.
- Flat faces at exactly the same height flicker and bake dark: 0.004 studs apart is enough.
- Two colours in one texture patch give a stepped edge: `detail` gives each its own patch.
- Blender dies with exit 139 and `amdhip64` in its log: the graphics driver failed. Run it again with `DSART_CPU=1` set.
- To see a player from all sides in Play: clone the character on the client, anchor only its root, remove the Animator and copy every `AnimationConstraint.Transform` right after `PostSimulation`. Without those joints the skin shows gaps.
- `holes.py` looks only at the first mesh. `fill_empty.py` takes one set of maps; give it their name when it is not the model's (`Boots 145 LeftFoot`).
- Roblox names parts after the mesh data, not the object: a mirrored copy needs its own `data.name`.
- In Git Bash here `cp` asks before overwriting and hangs: use `command cp -f`.
