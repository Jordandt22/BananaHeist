# Real lobby built

The creator asked for the actual bank map to be built next from the reference pictures, starting with the lobby. The lobby stage is built in the cloud place Banana Heist and saved as version 35. **Waiting for the creator's look before the rest is built.** Reference: `Reference Images/map/scene_lobby.png`.

![[Lobby from staff side 2026-12-25.jpg]]
![[Lobby from front doors 2026-12-25.jpg]]
![[Lobby in game 2026-12-25.jpg]]

## New pieces, all in `Workspace.Bank`

| Name | Parent | What |
|---|---|---|
| `Walls` | `Bank` | Every wall of the bank rebuilt at the same size and place, now sandy |
| `Lobby` | `Bank` | Checked floor, panelling, six windows, arched front doorway with open doors, clock, four columns, queue ropes, four plants, benches, two banana pictures, signs |
| `TellerArea` | `Bank` | Checked floor, panelling, both counters with lamps |
| `ManagersOffice` | `Bank` | Wood floor and panelling only; it is open to the lobby over the counter, so it is seen from there. No furniture yet |
| `Ceiling` | `Bank` | Over the lobby, tellers and office |
| `Lamps` | `Bank` | 11 hanging lamps with lights |

- Layout, openings and `BankMarkers` are unchanged. The Lighting settings are unchanged too; the lamps do the work.
- The windows are solid blue, as in the reference, so nobody sees through them.
- The front doors stand open to the street. Doors that open and close would need code.
- The old walls, lobby, teller and office blocks are in `ServerStorage.Retired.BankBlockout`. The other rooms, street, alley and van are still plain blocks in `Workspace.BankBlockout`, and the rooms at the back have no ceiling.
- `ServerStorage.TEMP_BankKit` is the building kit for the remaining rooms. Delete it when the bank is finished.

## Checked

- A box 7.9 wide (9.9 at the front doors and vault) fits every opening.
- In Play, both guards kept walking their routes, the lobby guard two full laps, never still for more than 1.5 s.
- The monkey, moved by script with the guards removed, walked from the lobby through the counter gap, office, staff hall and side door to the van without getting stuck.
- Camera: it first slid inside the window glass near the front wall. The wall trim, glass and plants are now solid to it, and the same spot is clear.

## Not checked

- A whole heist with card and bag in the new lobby, more than one player, and speed on a phone (about 1,000 parts so far).
