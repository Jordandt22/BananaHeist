# Each player gets their own bandana colour

Finishes what the creator asked for in [[2026-12-25 43 Players get coloured bandanas]]; the bandana itself is in [[2026-12-25 44 Bandana on the monkey]].

- Players get the first free colour when they join, in this order: blue, yellow, green, pink (3D Modeling 1's tints, in `BandanaConfig`).
- A player keeps their colour until they leave, then it is free for the next one. A fifth player would share the first colour.
- Clients can read a player's colour from the attribute `BandanaColor`, for example to colour names in the UI.

## Tested

- Three simulated players: three different colours, kept after dying and after a lost heist, and the bandana stays on when knocked down.
- By rules test only: the fourth and fifth player, and a colour that comes free (7 checks).

## Not tested

- Four real players at once, or someone joining after another has left.
