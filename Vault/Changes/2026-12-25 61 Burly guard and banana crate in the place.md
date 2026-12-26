# Burly guard and banana crate in the place

The creator approved both looks on 2026-12-25. Both are in the place Banana Heist, version 40. All IDs are in `Art/assets.json`.

## Burly guard

- `ServerStorage.Characters.Guards.Big`. Patrols now pick the tall, round or burly guard at random.
- 5.99 studs tall and 4.8 wide with his arms at rest, 19,072 triangles in 15 R15 parts.
- He has the attribute `WideArms`, like the round guard. With the newer clips his hands went up to 0.87 studs into his body; with the older ones 0.08 at most.
- Tested in Play: he patrols and chases, and the game logged no errors. Not seen: a whole lap of either route, the "!" and "?" above his head, and him knocking a player down.

**Not right yet:** with the older clips his feet leave the floor line, as the round guard's do. While he walks the lower foot goes from 0.49 studs under the floor to 0.38 above it. See [[2026-12-25 40 Small banana bag and better guard walk]]. Coding has the numbers.

## Banana crate

- `ServerStorage.Props.BananaCrate`, ready for Map Building to place; not on the map yet.
- 6.18 wide, 3.10 deep and 4.73 tall, 13,564 triangles in one mesh. The size was chosen by 3D Modeling 2, close to the stand-in pile.
- It has no collision of its own.
