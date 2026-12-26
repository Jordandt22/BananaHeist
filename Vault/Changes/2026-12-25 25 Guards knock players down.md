# Guards knock players down

The creator decided on 2026-12-25 what a catch does: one hit knocks the player down with a silly injury, a teammate can help them up, and when everyone is down the heist is lost (so solo, one catch ends it). Coding built it. Adds to [[2026-12-25 14 Guards chase and search]].

## How it works

- A guard who reaches the player it is chasing knocks them down, then goes back to its patrol. Guards ignore players who are down.
- A teammate holds the "Help up" button close to them. Nobody can help themselves or help while down.
- When every player is down the heist is lost. It then starts over: everyone at the spawn, stars, guards and bags reset.
- Resetting your character while down does not get you up. If the last player standing leaves, the heist is lost.
- Guards now walk and run with Roblox's standard R15 animations.

## Starting numbers (chosen by Coding, not tuned or approved)

| Number | Value | Config |
|---|---|---|
| Holding the button to help up | 3 s | `InjuryConfig` |
| Reach for helping up | 8 studs | `InjuryConfig` |
| Guards ignore you after getting up | 2 s | `InjuryConfig` |
| Catch reach | 5 studs across, 6 up or down | `GuardConfig` |
| Lost heist to a fresh start | 6 s | `HeistConfig` |

## Placeholders

- Lying flat on the floor, until the silly injuries are designed.
- The on-screen messages, until UI Builder makes the real ones.
- Starting over by itself, until there is a lobby.

## Tested in Play, on the real bank routes

- Solo: caught, stayed down after a character reset, heist lost, clean restart.
- Two simulated players: one down keeps the heist going; letting go of the button early does nothing; the full hold gets them up and moving; both down loses; the last one standing leaving loses; two guards after one player both let go.
- A guard walks past a body in the hall without a detour. Tall guard walks and runs correctly.

## Not tested

- Three or four players, a phone or controller, real people playing, and a guard reaching a player on the teller counter with the new catch.
