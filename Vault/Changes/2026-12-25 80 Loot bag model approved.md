# Loot bag model approved

The creator approved the look of the black duffle bag on 2026-12-25, made from the picture in [[2026-12-25 59 Black duffle loot bag reference approved]]. It is baked and uploaded: model 138527689316506, approved and active (`Art/assets.json`). It is not in the place yet; the game still shows the yellow block.

- 1.69 studs wide, 0.70 high and 0.58 deep, within the space between the monkey's head and tail (1.8, 0.7 and 1.3).
- One mesh of 5,376 triangles with one 512 texture set, because up to four bags can be on screen.
- Script: `Art/build/LootBag.py`.
- Checked: no broken faces and no overlapping texture. The baked bag looks like the approved one.

**Small differences from the picture:** fainter creases near the ends, and banana tips that look narrower from the end. The black looks greyer in the previews; it still has to be compared in Studio.

**Still to do:** put it in `ServerStorage.Props.BananaBag`, then look at it in Play on the moving monkey, against the head and the lowered tail, and on the floor.
