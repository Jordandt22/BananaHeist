# Rest of the bank built

The creator approved the lobby's look ([[2026-12-25 52 Real lobby built]]) and asked for the rest of the bank to match it. Built in the cloud place Banana Heist and saved as version 43. References: `scene_vault.png` and `scene_front.png` in `Reference Images/map/`.

![[Bank front 2026-12-25.jpg]]
![[Vault 2026-12-25.jpg]]
![[Staff hall 2026-12-25.jpg]]
![[Security room 2026-12-25.jpg]]
![[Managers office 2026-12-25.jpg]]
![[Break room 2026-12-25.jpg]]
![[Alley 2026-12-25.jpg]]

## New pieces, all in `Workspace.Bank`

| Name | Parent | What |
|---|---|---|
| `Vault` | `Bank` | Grey checked floor, deposit boxes on three walls, plain green door wall, three banana crates |
| `StaffHall` | `Bank` | Grey checked floor, panelling, signs, water cooler, notice board, three banana pictures |
| `ManagersOffice` | `Bank` | Now with desk, chair, cabinets, rug, plant and portrait |
| `SecurityRoom` | `Bank` | Screen wall, long desk, two chairs, lockers, snack table, plants |
| `BreakRoom` | `Bank` | Kitchen, fridge, round table with three chairs, sofa |
| `Outside` | `Bank` | Bank front with windows, porch, two columns and pointed roof, "BANK" sign, side walls, back wall, flat roof, open side door |
| `Alley` | `Bank` | Paving, pink neighbour building, end wall, bins, boxes |
| `Street` | `Bank` | Pavements, road, neighbour buildings, trees, lamp posts, grass |

`Ceiling` now covers every room, and `Lamps` holds 27 lights.

- **Banana crates:** `BananaCrate_1` (3D Modeling 2's model) stands on the tagged `BananaPile` block, which is now invisible and still does the work and the collision. `BananaCrate_2` and `_3` are decoration with invisible blocks, `CrateBlock_2` and `_3`; no bag can be filled there.
- **Stand-ins left:** the grey sliding vault door, the red card reader and the yellow van block (`BankBlockout.Van`).
- **Kept free for the round vault door:** the space listed in [[Map Plan]].
- The security screens are decoration. The side door and front doors stand open.
- `BankMarkers` positions, the layout and the Lighting settings are unchanged. All other blockout pieces are in `ServerStorage.Retired.BankBlockout`. `TEMP_BankKit` is deleted.

## Checked

- Boxes 7.9 wide fit all the 8 wide openings, and 9.9 wide fit the vault and the front doors (there only the stone trim near the top touches). The path of the sliding door is clear.
- In Play for 52 s: both guards and the manager kept going round all their points, never still longer than their normal stops.
- The monkey, moved by script with the guards removed, got through every room but the shut vault without getting stuck. Walking at 16: 11.8 s from the van through the front doors, counter gap and office to the vault door, 10.1 s from the vault door through the alley to the van.
- No console errors. 60 frames per second on the creator's computer, about 3,200 parts.

## Not checked

- A full heist with card and bag in the finished bank (Coding was asked to run it), more than one player, or a phone.
