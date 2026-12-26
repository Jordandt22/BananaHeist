# Bank blockout built

Map Building built the approved layout as plain anchored blocks in the Roblox cloud place **Banana Heist** (place 116562698789825), saved as Team Create **version 7**. The creator chose this place over the local file `Game/bananaheist.rbxl`. Sizes and room names are in [[Map Plan]].

## New pieces

All are in `Workspace.BankBlockout` (a Folder), one Model per area:

| Name | Holds |
|---|---|
| `Vault`, `SecurityRoom`, `StaffHall`, `ManagersOffice`, `BreakRoom` | `Floor` |
| `TellerArea` | `Floor`, `Counter_1`, `Counter_2` |
| `Lobby` | `Floor`, `Column_1` to `Column_4` |
| `Walls` | all bank walls, with door openings and lintels |
| `Street` | `Sidewalk`, `Road` |
| `Alley` | `Ground`, `NeighbourBuilding`, `EndWall` |
| `Van` | `VanBlock` |

The place's default `SpawnLocation` moved from (0, 0.5, 0), which is now inside the lobby, to (34, 0.7, 68) on the road by the van. It is for testing.

## Tested in Play (default character, speed 16)

- Front route, van to vault: 9.3 s in, 9.2 s out.
- Alley route, van to vault: 10.1 s in, 10.0 s out.
- The counter stops walking, but a player can jump over it.

Timed with a script walking set points, one player, no doors, bags or guards.

## Added to make it work (not in the approved drawing, creator to confirm)

- A 6 stud gap in the teller counter. The drawing shows no way from the lobby to the staff side.
- A wall with a doorway between the manager's office and the teller area.
- An end wall that closes the back of the alley.
