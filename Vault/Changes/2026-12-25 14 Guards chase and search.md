# Guards chase and search

The creator decided on 2026-12-25 what a guard does after "!": it chases the player it spotted and, if it loses them, searches where it last saw them before going back to its patrol. Built and playtested by Coding. This answers the first open point in [[2026-12-25 09 Guard patrols and spotting built]].

## How it works

- **Chase:** runs after the player, around walls and through doorways. It stays on the player it spotted even if they drop the bag or leave the staff area.
- **Search:** after 1 s out of view it walks to the last place it saw the player, then looks around nearby. The "?" drains while it looks. Seeing the player again restarts the chase at once.
- **Giving up:** it walks back to its route and has to spot the player from scratch. The star stays.
- Patrols now find their way around obstacles too, so route points no longer need clear straight lines between them.
- Guard models: a random one per route from `ServerStorage.Characters.Guards` (agreed with 3D Modeling 2), else the dummy.

## Starting numbers (chosen by Coding, in `GuardConfig`, to tune by playing)

| Setting | Value |
|---|---|
| Chase speed | 14 (players 16) |
| Out of view before it loses you | 1 s |
| Search speed | 10 |
| Search time, from arriving | 8 s |
| Search area | 14 studs around the last sighting |

## Tested in Play, bank blockout, one player

- Chased from the staff hall through the office and the counter gap into the lobby, and stopped 3 studs from the player.
- Followed a running player round the building, lost them three times at corners and found them again.
- With the player gone: searched for 8 s, walked back to the route, then ignored the player empty-handed.
- 12 specs for the decisions pass (`Game/tests/GuardBrain.spec.luau`).
- Found and fixed: the search time used to include the walk there, so a far-away guard never looked around.

## Noticed

- A guard is hard to shake off: it saw the player again after each corner. Worth judging by hand.

## Not tested

- Two or more players, two guards chasing at once, phone.

## Open, for the creator

- What happens when a guard catches a player. For now it stops beside them.
- Whether a guard turns to follow a player while the "?" fills (still open from entry 09).
