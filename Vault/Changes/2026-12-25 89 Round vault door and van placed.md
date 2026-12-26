# Round vault door and van placed

The creator asked for the swinging vault door ("Yes, make it swing"). The approved door, frame and getaway van are now in the bank, saved as version 62. The code is Coding's, the models are from 3D Modeling 1 and 2.

![[Vault door shut 2026-12-25.jpg]]
![[Vault door open 2026-12-25.jpg]]
![[Vault door in game 2026-12-25.jpg]]
![[Getaway van 2026-12-25.jpg]]

## Placed

| Name | Parent | Where |
|---|---|---|
| `VaultDoor` (Model, tag `VaultDoor`, `SwingDegrees` -180) | `BankMarkers` | pivot (-14.70, 7.84, -19.91), on the hinge |
| `VaultFrame` | `Bank.Vault` | pivot (-21, 7.84, -19.12) |
| `SillRamp`, new, invisible | `Bank.Vault` | 8 wide, 1.56 high, z -17.1 to -20.6 |
| `VaultHallRound`, 22 wall pieces | `Bank.Walls` | round opening, radius 7.2; the frame hides the cut edges |
| `PaintRound`, the green paint behind them | `Bank.Vault.DoorWall` | same shape |
| `KeycardReader`, still the red block | `BankMarkers` | moved from x -14.5 to (-11.5, 3.5, -17.3) |
| `GetawayVan` | `Bank.Street` | (60, 0.2, 59), nose to +X, rear doors open towards the bank |

- **Why `SillRamp`:** the frame's steel edge drops 1.5 studs into the vault too steeply for guard pathfinding, so no path was found at any body width. 3 studs of ramp is the shortest that worked; it is 3.5. Keep it when changing the vault.
- **Retired:** the three old wall pieces, their paint and the grey sliding door in `ServerStorage.Retired.VaultSquareOpening`, the yellow van block in `ServerStorage.Retired.BankBlockout`. Only one part has the `VaultDoor` tag.

## Checked

- The swing touches only its own frame, tested every 5 degrees.
- In Play, with the card used at the reader: the wheel turns, the door is fully open within 2.5 s, and the reader turns green.
- Paths for a body 5.5 wide, no jumping: found in and out with the door open, none with it shut.
- The staff hall guard keeps walking full laps. With the vault open and guards undisturbed, the spot beside the crate was in his view for 0.3 s in 68 s.
- The monkey, moved by script with the guards removed, walked in and out over the edge in the middle and near both sides, and up into the van. Walking at 16: vault to van by the alley 11.3 s, van to vault by the front 12.8 s.
- No console errors.

## Not checked

- A loaded bag over the edge, a guard chasing through the opening, and a full heist. Coding tests these next.
- More than one player, or a phone. The creator has not played the finished bank yet.
