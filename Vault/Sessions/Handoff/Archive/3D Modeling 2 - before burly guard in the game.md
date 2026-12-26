# Handoff: 3D Modeling 2

Updated 2026-12-25.

## Now: the burly guard (`GuardBig`)

- Script `Art/build/GuardBig.py`, built on 2026-12-25 from the approved sheet: 5.01 wide, 5.99 tall, 19,072 triangles, unbaked. Renders sent to the creator; **their approval of the look is still open, so no bake or upload yet.**
- The four test poses (unbaked) show no gaps. Arms rest 16 degrees out; the build prints how close they come to his body (they touch it below about 5 degrees).
- After approval: `make.py GuardBig --bake` (one bake at a time), rig (`rig15.py -- GuardBig --poses`), upload, place as `Big`, then check `GuardAnimator`'s clips in Play, feet and hands (see Next).

## Also waiting for approval: the banana crate (`BananaCrate`)

- Script `Art/build/BananaCrate.py`, built on 2026-12-25 from `Reference Images/map/banana_crate.png` while the burly guard waits: 6.18 long, 3.10 deep, 4.73 tall, 13,564 triangles in one mesh, unbaked. The note gives no size, so I took about that of the `BananaPile` stand-in (6 x 3 x 4). **No bake or upload before the creator approves it.**
- The bananas are whole shapes pushed apart by the script, with the faces nobody can see cut away. The build looks for holes from 90 directions and must report 0.
- After approval: `make.py BananaCrate --bake`, upload, then tell Map Building it is ready or ask for spots.

## Done: the round guard (`GuardRound`)

- In the game ([[2026-12-25 37 Round guard in the game]]): `ServerStorage.Characters.Guards.Round`, place version 24, model 84398106377658. Script: `Art/build/GuardRound.py`. The shape tools every human shares are in `Art/kit/human.py` (copied from the tall guard's script, which keeps its own).
- He rests with his arms 35 degrees out, not 12: any lower and they sink into his belly (the build prints the clearance).
- **Feet while moving:** Coding changed the animations ([[2026-12-25 40 Small banana bag and better guard walk]], place version 26). The newer clips 913402848 (walk) and 913376220 (run) are the default, and a guard model with the attribute `WideArms` = true keeps the older ones. `Round` has it. No hip scaling for now, so by Coding's measurements his shoes still sink and float (-0.51 to 0.23 studs); the tall guard's walk is right (-0.13 to 0.03). If `Round` is ever swapped for a new upload, set `WideArms` again.
- **To check from 2026-12-27:** Coding's two-player test on 2026-12-25 logged "No asset content representation found" for his texture pack 94411889689062. Roblox says it is Approved and Active, and new packs do this for a day or more (see [[Tool Notes]]). Nobody looked at him in those windows. If it still logs then, or he looks untextured, look into it.

## Done: the tall guard

- In the game ([[2026-12-25 22 Tall guard in the game]]): `ServerStorage.Characters.Guards.Tall`, place version 16. Coding has since added the walk and run in code. His feet floated in the first clips; Coding fixed his walk (see the round guard).
- If he changes: rebuild and bake (`make.py GuardTall --bake`), rig (`blender -b --factory-startup -P Art/kit/rig15.py -- GuardTall --poses`), upload `rig/GuardTall_R15.glb`, then swap the whole model. `rig15_place.luau` refuses to replace one that is already there.

## Next

1. Finish the burly guard (above; Coding dropped its limit of 4 wide). Name in the place: `Big`; check the clips `GuardAnimator` plays on him, feet included. If the newer clips push his hands into his body, set `WideArms` = true on his model. Civilians: `ServerStorage.Characters.Civilians`.
2. Every human rests with the arms 12 degrees out from straight down, joints unrotated (agreed with Coding), so shared animations look alike.
3. Queue from Ideas & Docs (2026-12-25), one at a time from the approved pictures: burly guard, banana crate, bank teller, young clerk, senior advisor, jogger, chef. Van, drill, keycard, banana gun and peel come later: Ideas & Docs says when. 3D Modeling 1 has the vault door, manager, old lady, businessman, tourist and loot bag.
4. 3D Modeling 1 has finished its changes to `Art/kit/rig15.py`: `extra` (the tail), `hand_turn` and `smooth_first`, explained at the top of the file. The tall guard comes out unchanged with it.

## Traps found

- **Thin ledges turn into dashed lines in Studio.** Seen nearly edge-on, a ledge under a pixel wide breaks into dashes: the tall guard's belt top (light, it catches the sky) and the lash line under his eyelids (dark). His texture is clean there. On the round and burly guards, slope or round the belt's top edge instead of a flat ledge, and make the lash line a painted band.
- **Buried skin bakes dark and bleeds out along the join** (found by 3D Modeling 1 on the monkey). On the tall guard it only shows as a faint uneven line above the cuffs. Use the crease shade in `paint` in `Art/build/Monkey.py`, which stays bright where there is no light at all, instead of `Graph.occlude`.
- **An arm that hangs close to a big belly tears the cloth open** when he lifts it, if shirt and sleeve are one skin. Make each sleeve a closed piece with a round end inside the shoulder, as in `GuardRound.py`. The burly guard will need the same.
- **Thin painted lines break up in Studio from about 4 studs away.** The round guard's smile is now a thin shape for that reason. Do the same for mouths on the burly guard and the civilians.
- A painted face needs its own patch in the texture, laid out from the front (`detail` in `GuardRound.py`), or it gets squeezed and smears.
- Skin hidden under clothes pokes through when a joint bends: cut it off just inside the cuff.
- Unbaked paint follows position in space, so it slides over a posed model (a "beard" in the pose renders). Judge poses on the baked model.
- QuadriFlow refuses a skin with a pinched edge and leaves the dense mesh without an error. `quads()` in the build script tries other grids and keeps the most accurate result.
- One material shared by several parts paints all of them: the hair painted on the nape also coloured the ears until it was limited to the nape.
