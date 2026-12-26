# Guard patrols and spotting built

Coding built the first part of [[Stealth and Detection]]: a guard walks a route, sees suspicious players, fills a "?" and turns it into "!" with the first star. How it fits together, and what the map must provide, is in [[Technical Architecture]].

## Starting numbers (chosen by Coding, to tune by playing)

| Setting | Value | Config |
|---|---|---|
| Sight range | 45 studs | `DetectionConfig` |
| Sight cone | 70 degrees | `DetectionConfig` |
| Time to be spotted | 0.8 s up close, 2.5 s at full range | `DetectionConfig` |
| Full meter back to empty | 3 s | `DetectionConfig` |
| Guard walking speed | 8 (players 16) | `GuardConfig` |
| Pause at each patrol point | 1.5 s | `GuardConfig` |

## Tested

- 13 specs for the sight and meter maths pass (`Game/tests/Detection.spec.luau`).
- In Play in the bank blockout, one player, with temporary routes: two guards walked every leg and paused; empty-handed in the lobby was ignored; a column and a solid wall blocked sight; leaving view drained the meter and the guard walked on; staying in view gave "!" and one star (1.40 s at 15 studs, 1.38 s expected).
- The player was moved into place by script, not walked by hand. Holding a weapon was only checked as a reason, not in front of a guard.

## Not tested

- Two or more players, phone, and how the numbers feel to a person playing.

## Open, for the creator

- What a guard does after "!". For now it stands still.
- Whether a guard turns to follow a player while the "?" fills. For now it stops but does not turn.

## Not built yet

- Civilians, noise, stars 2 and 3, the real weapon and bag. No routes or staff areas are placed in the saved map yet.
