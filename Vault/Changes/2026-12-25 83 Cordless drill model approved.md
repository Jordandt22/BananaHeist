# Cordless drill model approved

The creator approved the look of the cordless vault drill on 2026-12-25, made from the picture in [[2026-12-25 62 Handheld vault drill reference approved]]. It is baked and uploaded: model 132371059127465, approved and active (`Art/assets.json`). It is not in the place yet, and no game code uses it.

- 2.05 studs long, 1.57 high and 0.51 wide. The grip sits in the monkey's hand.
- The bit is a separate piece, so it can spin.
- 9,810 triangles in two meshes with one 1024 texture set. Script: `Art/build/Drill.py`.
- Checked: no holes, no overlapping texture, and the baked drill looks like the approved one.

**Holding it:** with the arm straight forward the drill clears the monkey's face by 0.09 studs. With the arm at 70 degrees it touches the cheek, so the pose has to keep the arm up.

**Small differences from the picture:** orange and yellow look duller in the previews (still to compare in Studio), the silver button lies flat on the slanted front of the battery, and the blocks round the back stand out a little more.

**Still to do:** put it in `ServerStorage.Props.Drill`. Coding decides how it is held and used; see the drill in [[Core Gameplay]].
