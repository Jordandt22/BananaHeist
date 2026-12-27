# Handoff: 3D Modeling 2

Updated 2026-12-27, for the start of a new session. The full older text is in [[3D Modeling 2 - before the version 3 sessions]].

## Current state

- **The shop fedora is in the place**, version 135 ([[2026-12-26 228 Fedora in the place]]): `ReplicatedStorage.Cosmetics.Fedora`, model 79712158341161. Tested alone in Play.
- **The top hat is in the place**, version 139 ([[2026-12-26 235 Top hat in the place]]): `ReplicatedStorage.Cosmetics.TopHat`, model 78593756939151. Tested alone in Play. `Art/build/TopHat.py`; after every bake run `py -3 Art/kit/fill_empty.py TopHat 125`.
- **The propeller cap is in the place**, version 151 ([[2026-12-26 249 Propeller cap in the place]]): `ReplicatedStorage.Cosmetics.PropellerCap`, model 102521143530459, with `Propeller` inside `Head`. Tested on a moving player ([[2026-12-26 250 Propeller cap icon approved and cap tested on a player]]). `Art/build/PropellerCap.py`; after every bake run `py -3 Art/kit/fill_empty.py PropellerCap 115`. `holes.py` reads only the first mesh of a baked file: use `--unbaked`. If Blender dies with `amdhip64` in the log (graphics driver, seen 2026-12-26), set `DSART_CPU=1`.
- **Seven item icons made from the models are approved** ([[2026-12-26 199 Item icons from the models approved]]) and handed to UI Builder. So are the bazooka's, the fedora's and the top hat's ([[2026-12-26 245 Bazooka, fedora and top hat icons approved]]). See "Item icons" below.
- Every model given to this session is approved, uploaded and in the place. The last one was the pastry chef, saved as version 114 ([[2026-12-26 157 Pastry chef approved and in the place]]).
- All five version 2 customers are in: old lady, jogger, businessman, tourist, chef.
- Check for a running Blender before every render or bake: 3D Modeling 1 works in parallel.
- Commit cc1aac3 (made by another session, pushed) holds all of this session's models. This handoff is newer than that commit.

## Item icons

- Banana gun, banana peel, keycard, drill, loot bag, guard baton, guard gun: `Art/out/Icons/<Item>.png`, 512 x 512, see-through. Sheet beside the current icons: `Art/out/Icons/for_approval.png`. The loot bag's still shows the old small bag; `icons.py LootBag` would now draw the duffle (needs the creator's yes).
- `py -3 Art/kit/icons.py [names] [--draft]` renders them from the baked GLBs (all seven 35 seconds, one 8). A new item is one entry in `ITEMS`. `py -3 Art/kit/icon_sheet.py [names]` makes the sheet.
- One camera and one set of lights, front pointing right, a cream outline so the black items show on the dark slots. The banana gun's green is raised, because its paint was made for the game's light. The keycard shows its back: the black stripe reads better when small than the chip.
- Not tried: the 13 and 15 pixel places (bag bar, crew panel), where the game tints a white icon. The simple icons should probably stay there; that is for UI Builder and the creator.

## Fedora

- `Art/build/Fedora.py`, 3,978 triangles, 2.16 x 2.07 x 1.00 studs on the 4.0 stud monkey; scale it with the monkey (4.8 studs is approved, [[2026-12-26 193 Bigger monkey approved, bag much bigger]]). References: `gear/hat_fedora.png` for the shape, `gear/hat_fedora_preview.png` for the place on the head.
- `py -3 Art/kit/hat_fit.py <Hat>` shows a hat on the monkey with its bandana and tests whether hair or cloth comes through. Hair under the brim is fine, hair on top of it is not.
- One lock at the back left (0.72 to 0.88 studs out, up to z 3.74) keeps any brimmed hat from going lower. The fedora gets past it with `TILT` 3 degrees forward, `BACK_RISE` and a brim that curves down behind; `SCALE` 1.05. A hat that sits low without a brim, like the propeller cap, will meet the same lock.
- Baked at 512, then `py -3 Art/kit/fill_empty.py Fedora 195` for the black space (run it again after every bake). `uvcheck.py`: no shared texture space.
- The picture contradicts itself: the front view has a dip in the top edge, the back view a full dome. The model follows the front, so the dip shows from behind too.
- How it was placed, for the next hat: insert, take only the mesh, scale it by 1.2, clear the metalness map, then hat CFrame = bandana CFrame times (-0.0002, 1.0238, -0.1436) (stats pivots of both, Blender (x, y, z) to Roblox (-x, z, y), times 1.2), and `Body` = hat CFrame :ToObjectSpace(head CFrame). It faces the right way without turning. The saved test player wears the Fedora, so just start Play.
- **How shop items attach** (`Game/src/shared/Cosmetics.luau`): `ReplicatedStorage.Cosmetics.<Id>` is a Model whose MeshParts are named after the body part they sit on (`Head`, `UpperTorso`, `LeftFoot`, `RightFoot`), each with an Attachment `Body` where the middle of that body part is; smaller parts go inside one of those. A missing item gets a plain stand-in. Ids: Fedora, TopHat, PropellerCap, Sunglasses, FakeMoustache, GoldChain, BowTie, Boots, Sneakers. Gun skins: `ReplicatedStorage.GunSkins.<Id>`, a SurfaceAppearance for the gun's `Handle`; ids GoldGun, GreenGun, OverripeGun.
- This session: hats, sunglasses, moustache, gold chain. 3D Modeling 1: boots, sneakers.

## My models

Mesh and texture IDs are in `Art/assets.json`, build scripts in `Art/build/`. Paths below are under `ServerStorage`. Attributes on a character are lost when the model is swapped: set them again.

| Model | Where | Model ID | Script | Remember |
|---|---|---|---|---|
| Tall guard | `Characters.Guards.Tall` | 138012690298280 | `GuardTall.py` | Entry 22 |
| Round guard | `Characters.Guards.Round` | 84398106377658 | `GuardRound.py` | `WideArms`, `PropScale` 1.15; arms 35 degrees out, lower goes into the belly; entry 37 |
| Burly guard | `Characters.Guards.Big` | 77897655574706 | `GuardBig.py` | `WideArms`, `PropScale` 1.5; entry 61 |
| Young clerk | `Characters.Clerk` | 75009228913853 | `Clerk.py` | No `WideArms`; entry 107 |
| Senior advisor | `Characters.Advisor` | 121817051397761 | `Advisor.py` | No `WideArms`; arms 38 degrees out, below 36 the hands touch the skirt; entry 120 |
| Jogger | `Characters.Customers.Jogger` | 134419726218337 | `Jogger.py` | No `WideArms`; hips at y 0.05 keep her feet flat in the crouch; entry 138 |
| Pastry chef | `Characters.Customers.Chef` | 131474336827101 | `Chef.py` | `WideArms`, `arm_turn` 0; entry 157 |
| Banana crate | `Props.BananaCrate` | 95030439548922 | `BananaCrate.py` | Three copies stand in the vault |
| Getaway van | `Props.GetawayVan` | 134743060351575 | `Van.py` | After a new upload swap only the meshes; the boxes in `Collision` were made in Studio |
| Cordless drill | `Props.Drill` | 132371059127465 | `Drill.py` | Bit points to -Z, `Bit` spins about its own Z axis |
| Card reader, keycard | `Props.CardReader`, `Props.Keycard` | 131837107245398 | `CardReader.py` | `Lens` has no SurfaceAppearance, so the code's colour shows; entry 96 |
| Guard baton | `Props.GuardBaton` | 121915662074726 | `GuardBaton.py` | Entry 137 |
| Guard gun | `Props.GuardGun` | 115796016587872 | `GuardGun.py` | Length 1.36 and the shifted `Grip` keep it inside the bigger hands; entry 155 |

## Outstanding

- **Not tested on the chef:** two players, a phone. Knocking him out works (Coding reports, 2026-12-26, one player).
- **Hiding spots are too close** (`CowerSpots` in the map, 3.0 studs apart): raised arms of neighbours go into each other. About 3.6 would clear it. That is Map Building's work. The creator and Map Building were told on 2026-12-26; nobody has asked for the change yet.
- **To check from 2026-12-28:** the console message "No asset content representation found". It is usual for new texture packs and fades in a day or two ([[Tool Notes]]). Seen for 108384297933731 (gold chain), 75987460652974 (sunglasses), 101672565514573 (chef, confirmed), 99469882280707 (probably the guard gun), 137813754816378 and 121884475073377 (probably jogger and baton), and since the fedora for 89011621517337, since the top hat for 74674864353356, and earlier for 94411889689062 (round guard, check from 2026-12-27). All of them drew correctly.
- **Small faults, left as they are:** a few faces at one wrist of the tall guard share texture space (194 texels; fix it if he is ever baked again). The burly guard's feet sink and float in the walk; only walk animations of his own would fix that. The advisor's shoe sinks in the walk, but she never walks in the game.

## Next steps

1. **Gold chain:** in the place ([[2026-12-27 265 Gold chain in the place]]). Its banana turns yellow-green in shade; the creator said "Leave it". Not version 168 (entry 270).
2. No shop item left to make: gun skins wait for version 5 (entry 262).

## Open questions

- Should the propeller cap's propeller spin in the game? (Coding's work; the model is ready for it.)

## How a character is made (works, use it again)

1. Copy the closest script: `Chef.py` or `GuardRound.py` for a big belly, `Jogger.py` for a slim body, `Advisor.py` for a skirt. Shape tools: `Art/kit/human.py`.
2. Preview with `py -3 Art/kit/make.py <Name>`, two or three rounds, then a sheet for the creator. Bake only after their yes, with `--bake`, one Blender on the machine at a time.
3. `Art/kit/uvcheck.py` for shared texture space, `Art/kit/holes.py` for gaps, `Art/kit/clipcheck.py` for hands against the body in the real walk and run clips.
4. `blender -b --factory-startup -P Art/kit/rig15.py -- <Name> --poses`, look at the poses, then upload `Art/out/<Name>/rig/<Name>_R15.glb`.
5. Fill in and run `Art/kit/rig15_place.luau` in Edit mode. Customers go in `Characters.Customers`; the code uses everyone in that folder in turn. Bank staff stand directly in `Characters`.
6. In Play: `/go` starts the heist, `/star` makes customers run and crouch, `/calm` resets them. Check hands, neck and soles, save the place, send "Studio free".

Rules for new humans: joints unrotated, arms 12 degrees out unless the body is in the way. Try both clip sets: the older one (`WideArms`) keeps hands out of a wide belly. A stiff long coat needs `CrouchDrop` (old lady 0.15). For a skirt: hips at 1.05, knees at about 0.6, arms about 29 degrees out or more.

## Traps found

- **The older clips tip the head back up to 23 degrees and 8 sideways**, and `clips.json` has no head angles. Pose that yourself. Blend jaw and neck widely (0.24 on the chef; 0.08 gave a zigzag), keep neck and shirt whole under the chin, and paint no shadow on skin that cloth slides over.
- **`SendAsync` hangs in `execute_luau`.** Put it in `task.spawn`.
- **Measure a held prop against the hand too**, or its end can go into an ear unnoticed.
- **Invisible floor blocks must reach 2 studs under the walls**, or a character leaning on the wall sinks half a stud.
- **CollisionFidelity only sticks once the part is in the place.**
- **Blender's previews show both sides of a face, Roblox only the front.** Test with rays from outside before uploading.
- **`ds.loft` can turn an open shape inside out** (the fedora's whole brim), and no render shows it. Run `holes.py --unbaked` before showing a sheet.
- **Thin ledges and thin painted lines break into dashes in Studio.** Round the ledges, paint bands, model mouths as thin shapes.
- **Faces buried where shapes meet bake dark and bleed out.** Keep faces with no light bright in the paint (`paint` in `Monkey.py`, `shaded` in `Drill.py`).
- **An arm close to a big belly tears the cloth** when shirt and sleeve are one skin. Make each sleeve a closed piece with a round end inside the shoulder.
- **Sleeve weights go by distance from the arm's axis**, not by height, or a flared hem tears. Keep buttons stiff, at the cloth's weight.
- **Two close parts with the same `detail` weight can share texture space.** Give one 0.91.
- **An outline moved inward by more than its corner radius crosses itself**, and the cut comes out empty without an error (`shrink` in `Drill.py` avoids it).
- Cut skin off just inside the cuff, or it pokes through when a joint bends.
- Unbaked paint slides over a posed model: judge poses on the baked one.
- QuadriFlow refuses a skin with a pinched edge without an error; `quads()` tries other grids.
