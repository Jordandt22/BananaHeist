# Vision cones lighter

The creator looked at pictures of the vision cones ([[2026-12-26 139 Vision cones built, baton in use]]) and said: "The opacity of the cone should be lighter, besides that everything else looks good".

## Vision cones

How solid the cone is (`VisionConeConfig`). The exact numbers are Coding's choice:

| Cone | Near the guard, before | Now |
|---|---|---|
| White (calm) | 70% | 55% |
| Yellow (suspicious) | up to 85% | up to 50% |
| Red (discovered) | 85% | 50% |

The far end went from 40% to 20% for all three. White is a little more solid than the others, because at 40% it hardly showed on the pale lobby floor.

## Also fixed: feet of scared customers

3D Modeling 1 found that the businessman's soles sank 0.11 studs into the floor while he cowered. `CivilianPoseController` now works out how far the hips sink from the real leg joints. Measured in Play: jogger and businessman stand exactly on the floor; the old lady is 0.02 studs above it, as before.

## Not tested

- The lighter cones on a phone, or with more than one player.
