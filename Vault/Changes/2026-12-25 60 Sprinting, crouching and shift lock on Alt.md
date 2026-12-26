# Sprinting, crouching and shift lock on Alt

The first of the three features the creator sent to Coding from [[Core Gameplay]]. The banana gun and choosing when to leave come next, in that order.

## Controls

| Action | Keyboard | Controller | Touch |
|---|---|---|---|
| Sprint (hold) | Left Shift | press the left stick | stand-in button |
| Crouch (press to switch) | C | B | stand-in button |
| Shift lock | Left Alt (creator) | | |

Only shift lock on Alt was the creator's choice; the other keys were picked by Coding.

## How it works

- The stamina bar empties in 4 seconds of sprinting and refills in 6 (creator approved). Standing still costs nothing.
- Run it empty and you must recover a quarter of the bar and press Shift again. The bar turns red until then.
- Crouching makes you slower and harder to notice. It does not shake off a guard who already spotted you.
- Sprinting or jumping stands you up. So does being knocked down.
- **Shift lock only works for players who turned on "Shift Lock Switch" in their own Roblox settings.** A game can change the key, but cannot turn that on.

## Starting numbers (chosen by Coding, not tuned)

| Number | Value | Config |
|---|---|---|
| Speeds | walk 16, sprint 22, crouch 8 | `MovementConfig` |
| Guards notice a crouching player | from 60% of the usual distance, taking 1.5 times as long | `DetectionConfig` |

## Stand-ins

- The crouch is a pose made by code, on top of the walk. No crouch animation yet.
- The stamina bar and touch buttons are plain, for UI Builder to replace.

## Tested in Play

- Real key presses: sprint, running empty, crouch, jumping while crouched, Alt for shift lock. Typing in chat does not crouch.
- A guard spotted a standing player after 2.0 s at 20 studs and a crouching one after 2.7 s. At 38 studs: 2.6 s standing, not within 7 s crouching.
- Two simulated players: the other player sees the crouch, also with a bag; knocked down while crouched, then helped up.
- Rules test: 8 of 8.

## Not tested

- Shift lock itself with the Roblox setting on (only that Alt triggers it), a controller, a phone, or a whole heist with sprinting and crouching.
