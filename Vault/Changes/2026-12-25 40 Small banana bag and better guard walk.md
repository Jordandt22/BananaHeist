# Small banana bag and better guard walk

## The bag (creator's choice, 2026-12-25)

The creator chose "Small bag on back" for how the monkey carries the bananas. This replaces the big stand-in from [[2026-12-25 32 Banana bags and the getaway van]].

- The stand-in is now 1.8 wide, 0.7 high and 1.3 deep. Together with the tail tip, that fits between the monkey's head and tail (measured by 3D Modeling 1). The real bag should stay within that size.
- While a bag is carried, the monkey's tail tips down 60 degrees. It goes back up when the bag comes off.

## The guards' walk

Fixes the feet reported in [[2026-12-25 37 Round guard in the game]].

- Guards now use Roblox's newer walk and run clips. A guard model with the attribute `WideArms` keeps the older ones, because the newer ones push the hands into a big belly. The round guard has it.
- Guards with short legs now step faster, to match how fast they move.

| Guard | Lowest foot point while walking | Planted foot, walking (8 is no sliding) | Planted foot, chasing (14 is no sliding) |
|---|---|---|---|
| Tall | -0.13 to 0.03 studs | 6.5 to 7.0 | 10.2 |
| Round | -0.51 to 0.23 studs, not fixed | 8.0, was 4.2 | 6.8 |

## Tested in Play

- The monkey as a temporary player character: standing, running and knocked down by a guard with the bag. The bag drops beside it. The tail was checked going back up after a bag was dropped with `/bag`.
- Both guards patrolling and chasing. No errors.

## Not done

- The round guard's feet still sink and float while he walks, and slide when he runs.
- The monkey is still not the players' character.
- The new bag was not tested again with two players.
