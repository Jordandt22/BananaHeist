# Map plan (layout approved 2026-12-25; real bank built)

One bank, seen from above. The sizes used in the blockout are listed below.

```
                        BACK
  +------------------+----------------+
  |      VAULT       |  SECURITY ROOM |
  |   (round door)   |    (cameras)   |
  +-------( )--------+------[ ]-------+
  |       STAFF HALL                  [ ] side door --> ALLEY
  +---[ ]-------------------+---------+                   |
  | MANAGER'S   TELLER      | BREAK   |                   |
  | OFFICE      COUNTER     | ROOM    |                   |
  +----- - - - - - - - - - -+---[ ]---+                   |
  |   o          LOBBY           o    |                   |
  |   o     (columns, queue)     o    |                   |
  +-------------[ front ]-------------+                   |
          SIDEWALK AND STREET            [ VAN ] <--------+
                        FRONT
```

- **Two ways in:** the front doors with the public, or the alley side door into the staff hall.
- **Two ways into the vault:** the manager's keycard (quiet), or a drill that takes time and makes noise (loud).
- **Van:** by the alley mouth, reachable from both doors.
- **Cover:** columns and the teller counter.
- **Rough size:** about 100 by 80 studs.

## Blockout (built 2026-12-25, see [[2026-12-25 08 Bank blockout built]])

In the Roblox cloud place Banana Heist (116562698789825), `Workspace.BankBlockout`. Plain blocks, no roof, no detailed models or lighting.

![[Bank blockout overview 2026-12-25.jpg]]

Axes: X runs left to right, back is -Z, front is +Z, and the middle of the bank is (0, 0). Room sizes are measured between wall centres; walls are 1 stud thick and 16 high inside.

| Area | Width x depth (studs) |
|---|---|
| Whole bank | 100 x 80 |
| Vault | 52 x 22 |
| Security room | 48 x 22 |
| Staff hall | 100 x 12 |
| Manager's office | 24 x 16 |
| Teller area | 48 x 16 |
| Break room | 28 x 16 |
| Lobby | 100 x 30 |
| Alley | 16 x 80 |
| Sidewalk, road | 12 and 28 deep, 160 long |
| Van block | 16 x 8, 9 high |

| Opening | Width x height |
|---|---|
| Front doors | 10 x 9 |
| Vault opening (square for now) | 10 x 10 |
| Side door and inner doors | 8 x 8 |
| Gap in the teller counter | 8 wide |

The doors and gap were 6 wide until [[2026-12-25 15 Bank doors and counter gap widened]]; the picture above is from before that.

Counter: 4 high, 3 deep. Columns: four, 5 across.

**Walking times, van to vault:** front 9.3 s, alley 10.1 s.

**Felt tight:** the staff hall. The camera is pushed close behind the player's head there, and every route to the vault uses it. Widening it to 16 was offered; the creator chose to keep it at 12 (2026-12-25).
**Felt too short:** both routes, and they take nearly the same time.

**Confirmed by the creator:** the gap in the teller counter, 8 wide.
**To confirm with the creator:** the wall between the office and the tellers, and the alley's end wall, were added to make the layout work.

**Tight for the burly guard (about 5 wide):** outside the break room, between the end of the counter and the nearest column, there are 6 studs. Coding's 5 stud wide test guard gets through, so the column stays. New doorways should be 8 studs or wider: at 6, guards may take the long way round.

## Real bank (started 2026-12-25, see [[2026-12-25 52 Real lobby built]])

In `Workspace.Bank`, one Model per area, same layout and sizes as the blockout.

![[Lobby from staff side 2026-12-25.jpg]]

| Area | State |
|---|---|
| Lobby, teller area | Built, look approved by the creator |
| Vault, staff hall, manager's office, security room, break room | Built, see [[2026-12-25 67 Rest of the bank built]] |
| Bank front, roof, alley, street | Built |
| Round vault door, getaway van | Placed, see [[2026-12-25 89 Round vault door and van placed]] |
| Card reader | Placed, see [[2026-12-26 98 Card reader placed, street longer]] |
| Teller, clerk and senior advisor behind the counter, on a 1.5 high step | Placed, see [[2026-12-26 109 Teller and clerk behind the counter]] and [[2026-12-26 121 Senior advisor behind the counter]] |

![[Bank front 2026-12-25.jpg]]

**Walking time in the finished bank:** van into the vault 12.8 s by the front doors, counter gap and office; vault to the back of the van 11.3 s by the alley.

### Round vault door: space it needs (placed, see [[2026-12-25 89 Round vault door and van placed]])

![[Vault door open 2026-12-25.jpg]]

- Hole in the vault wall (z -18): radius 7.2 around (-21, Y 7.84), cut off at the floor. About 8 wide at foot height.
- Steel frame: x -29.3 to -12.7, up to Y 16.1. No trim or panels there, so the ceiling trim has to stop on both sides of it.
- Ramp in the staff hall: 8 wide, out to z -14.2. The hall guard walks along z -12, and his laps were checked with it in place.
- Swing in the vault: hinge at x -14.7, open door reaches x -1.7 and 4 studs out from the wall. Keep the wall clear to x -1.5 (trim no deeper than 0.2) and the floor clear within 13.5 studs of the hinge.
- Exact numbers: frame origin and the shut door's middle at (-21, 7.84, -19.12). Hinge pin at x -14.70, z -19.91. It turns from 0 to -180 degrees about the vertical axis. Checked in Studio.
- Card reader: at x -11.5, between the frame (ends x -12.7) and the panelling (starts x -10.3).
- `SillRamp`, an invisible ramp on the vault side of the steel edge, z -17.1 to -20.6. Guards find no way through without it.
- With the vault open, the hall guard sees the spot beside the banana pile for about 0.3 s in two laps.

**Start:** players appear on the road at (34, 68), on an invisible `SpawnLocation` level with the road ([[2026-12-25 93 Spawn pad hidden]]).

**Getaway drive (Coding):** the van drives 80 studs towards +X. Keep the road at z 54 to 64 free up to x 150, and the camera spot around (39, 7, 69). The street ends at x 200.

**Left to do:** front and side doors that open.

## Markers the code looks for (from Coding, 2026-12-25)

- **Patrol route:** a Folder tagged `GuardPatrol` holding small invisible anchored parts named `1`, `2`, `3`... on the floor. One guard per route walks them in order and loops. Guards walk around walls and columns, so legs don't have to be clear straight lines.
- **Staff-only area** (staff hall, vault, security room and so on): an invisible part filling the room, tagged `SuspiciousZone`, with CanCollide, CanQuery and CanTouch off and a string attribute `ZoneName`, such as "In the vault".

### Placed (creator approved, see [[2026-12-25 21 Guard routes and staff-only areas placed]])

In `Workspace.BankMarkers`, separate from the blockout so they stay when the blocks are replaced. All are invisible except the vault door and the card reader.

| Route | Points (X, Z), at floor height | Lap |
|---|---|---|
| `Patrols.Lobby` | (-27, 16), (27, 16), (27, 35), (-27, 35) | about 25 s |
| `Patrols.StaffHall` | (-42, -12), (27, -12), security room (27, -27), (40, -27), back to (27, -14) | about 31 s |

`StaffOnly` holds one area per room: `Vault`, `SecurityRoom`, `StaffHall`, `ManagersOffice`, `TellerArea`, `BreakRoom`. The lobby, front doorway, counter gap, street and alley are not suspicious.

**Unwatched time per lap, patrols undisturbed:** vault doorway about 21 s, alley side door about 26 s, counter gap about 14 s (longest stretch each).

### Bag and van (see [[2026-12-25 27 Banana pile and van area placed]])

| Piece | Tag | Centre (X, Y, Z) | Size |
|---|---|---|---|
| `BananaPile`, an invisible block under the first banana crate in the left part of the vault, moved from z -34 on 2026-12-25 | `BananaPile` | (-40, 2.5, -30) | 6 x 3 x 4 |
| `GetawayVan`, an invisible area 5 studs past the van block on every side | `GetawayVan` | (60, 6, 59) | 26 x 12 x 18 |

### Keycard and vault door (see [[2026-12-25 50 Vault door, card reader and manager route placed]])

| Piece | Tag | Centre (X, Y, Z) | Size |
|---|---|---|---|
| `VaultDoor`, the round door (Model, `SwingDegrees` -180) | `VaultDoor` | pivot on the hinge (-14.70, 7.84, -19.91) | about 14 x 13.4 |
| `KeycardReader`, a Model on the staff hall wall right of the vault frame | `KeycardReader` on its part `Lens` | pivot (-11.5, 3.5, -17.5) | 1.14 x 1.7 x 0.64 |
| `ManagerRoute`, points 1 to 3 in the manager's office | `ManagerRoute` | (-45, 1, 5), (-31, 1, 5), (-34, 1, -2) | 1 x 1 x 1 |
| `DrillSpot`, on the hall side of the vault door, see [[2026-12-26 130 Drill marker placed]]. The driller stands on the steel ramp in front, so tell Coding if the ramp changes | `DrillSpot` | (-17.3, 4.77, -18.34) | 1 x 1 x 1 |
| `GatherSpot`, where the crew gathers and readies up, behind the van, around the `SpawnLocation`, see [[2026-12-26 146 Gathering spot marker placed]]. The painted yellow ring shows it, see [[2026-12-26 152 Yellow ring at the gathering spot]] | `GatherSpot` | (34, 5.2, 68) | 14 x 10 x 14 |

The door swings on its hinge into the vault and folds back against the wall.

### Customers, crouching spots and extra guards (version 2, see [[2026-12-26 114 Markers for customers and extra guards placed]])

![[Version 2 spots 2026-12-26.png]]

In `Workspace.BankMarkers`. Same kind of parts as the patrol routes: numbered, invisible, 1 x 1 x 1, no collisions.

| Folder | Tag | Points (X, Z) |
|---|---|---|
| `Civilians.AtTeller`, `Civilians.AtClerk` | `CivilianRoute` | (2.4, 13.2) and (12, 13.2), facing the counter; a single point means standing there |
| `Civilians.LeftLoop` | `CivilianRoute` | (-24, 33), (-14, 33), (-14, 21), (-24, 21) |
| `Civilians.RightLoop` | `CivilianRoute` | (24, 33), (17, 33), (17, 21), (24, 21) |
| `Civilians.DoorsToRightBenches` | `CivilianRoute` | (4, 35), (28, 26), (42, 26) |
| `Civilians.DoorsToLeftBenches` | `CivilianRoute` | (-4, 35), (-28, 26), (-42, 26) |
| `CowerSpots` | `CowerSpots` | (-39, 19), (-39, 22), (-39, 25), (-39, 28), (-39, 31), (-42, 17), (-42, 20), (-42, 34), facing the lobby |
| `GuardArrival` | `GuardArrival` | (-110, 59), (-110, 65), at Y 0.2, facing the front doors |
