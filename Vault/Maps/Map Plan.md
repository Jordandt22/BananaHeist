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

### Glass wall on the teller counter (built, see [[2026-12-26 176 Glass wall built on the teller counter]]; look approved, [[2026-12-26 180 Glass wall look approved]])

Look chosen by the creator from a drawing, see [[2026-12-26 166 Long glass wall chosen for the teller counter]]. Picture B:

![[glass_panels-v1.png]]

- On `Counter_2`, the long counter, only. The glass stands at z 11.05, in front of the lamps, from the counter top (Y 5) to Y 9.2.
- Green posts at x -16.55, -12, -2.4, 7.2, 16.8 and 21.05, with gold feet. A green beam with a gold line runs along the top.
- Three slots at the bottom with gold trim, 2.4 wide and 0.75 high, middle at x -7.2, 2.4 and 12.
- Pale blue see-through glass, one pane between each pair of posts, so five panes.
- Whole glass stops the shot that breaks it; later shots go through, see [[2026-12-26 167 Whole glass stops the first shot]].
- `Workspace.Bank.TellerArea.GlassWall`: `Frame` stays when the glass breaks; `Pane_1` to `Pane_5` (left to right) are tagged `Breakable` and `Glass`.
- **The panes are solid since version 120.** A banana shot or guard bullet breaks the pane it hits (Coding, tested). Guards see through them.
- When the bazooka breaks the counter, the glass wall on it shatters too, see [[2026-12-26 218 Glass shatters with the teller counter]].
- Solid panes do not close the counter: a monkey can jump over the wall from the counter's front edge (tested).

![[Glass wall 2026-12-26.jpg]]

### Breakable walls (built, see [[2026-12-26 216 Three breakable walls built]])

Chosen by the creator, see [[2026-12-26 198 Three breakable walls chosen]]. Each hole is 8 wide and 8 high; positions are the middle of the hole (X, Z). In the place: `Workspace.Bank.BreakableWalls.Section_1` to `Section_3`, tags `Breakable` and `BazookaOnly`. The breaking works (Coding, tested).

| Wall | Between | Middle | Moved for it |
|---|---|---|---|
| 1 | Tellers and staff hall | (-17, -6) | nothing |
| 2 | Break room and alley | (50, 5) | break room table and chairs |
| 3 | Security room and alley | (50, -29), moved from -23.5: the open side door leaf covers the wall there | the donut table, into the corner; the plant stays |

### Other breakable pieces (ready, see [[2026-12-26 234 Window openings and breakable pieces ready]])

The breaking works: Coding tested walls, counters, two windows, queue posts and a crate in Play, and all were whole again in the next heist.

| Piece | In `Workspace.Bank` | Tags |
|---|---|---|
| Teller counters, one piece each; the glass wall is inside `Counter_2` | `TellerArea.Counters.Counter_1`, `Counter_2` | `Breakable`, `BazookaOnly` |
| Glass panes | `TellerArea.Counters.Counter_2.GlassWall.Pane_1` to `Pane_5` | `Breakable`, `Glass` |
| Front windows, glass and bars of both sides; the arched hole (6.1 wide, 4.8 to 12.2 above the lobby floor) and the green frame stay | `BreakableWindows.Window_1` to `Window_6` | `Breakable` (no `BazookaOnly`: that tag also means the orange glow, which is for wall sections and counters) |
| Queue posts, each with the rope to its right | `Lobby.QueueRopes.Post`, 8 of them | `Breakable` |
| Vault crates 2 and 3 | `Vault.BananaCrates.BananaCrate_2`, `BananaCrate_3` | `Breakable` |

Only the bazooka breaks the queue posts and crates, see [[2026-12-26 238 Only the bazooka breaks posts and crates]]. `BananaCrate_1` is the loot and must never break.

## Markers the code looks for (from Coding, 2026-12-25)

- **Patrol route:** a Folder tagged `GuardPatrol` holding small invisible anchored parts named `1`, `2`, `3`... on the floor. One guard per route walks them in order and loops. Guards walk around walls and columns, so legs don't have to be clear straight lines.
- **Staff-only area** (staff hall, vault, security room and so on): an invisible part filling the room, tagged `SuspiciousZone`, with CanCollide, CanQuery and CanTouch off and a string attribute `ZoneName`, such as "In the vault".

### Placed (creator approved, see [[2026-12-25 21 Guard routes and staff-only areas placed]])

In `Workspace.BankMarkers`, separate from the blockout so they stay when the blocks are replaced. All are invisible except the vault door and the card reader.

| Route | Points (X, Z), at floor height | Lap |
|---|---|---|
| `Patrols.Lobby` | (-27, 16), (27, 16), (27, 35), (-27, 35) | about 25 s |
| `Patrols.StaffHall` | (-42, -12), (27, -12), security room (27, -27), (40, -27), back to (27, -14) | about 31 s |

**Random routes (version 3, see [[2026-12-26 194 Two new routes for each guard]]):** the points above are route A. Folders `B` and `C` inside `Patrols.Lobby` and `Patrols.StaffHall` hold two more each. Every guard picks one of its three at random per heist and starts at point 1.

![[guard_routes-v1.png]]

| Route | Points (X, Z) | Lap |
|---|---|---|
| `Lobby.B`, break room and right side | (30, 0), (27, 16), (27, 34), (-13, 34), (-13, 16), (24, 16) | about 30 s |
| `Lobby.C`, behind the counter and left side | (-42, 13), (-21, 2), (14, 0), (-21, 2), (-27, 16), (-13, 16), (-13, 34), (-27, 34) | about 37 s |
| `StaffHall.B`, hall and manager's office | (40, -12), (0, -12), (-39, -12), (-39, 2), (-39, -12), (0, -12) | about 34 s |
| `StaffHall.C`, security room and side door | (10, -26), (40, -27), (27, -27), (27, -12), (42, -12), (-5, -12), (27, -12) | about 35 s |

`StaffOnly` holds one area per room: `Vault`, `SecurityRoom`, `StaffHall`, `ManagersOffice`, `TellerArea`, `BreakRoom`. The lobby, front doorway, counter gap, street and alley are not suspicious.

**Unwatched time per lap, patrols undisturbed (route A only, B and C not measured):** vault doorway about 21 s, alley side door about 26 s, counter gap about 14 s (longest stretch each).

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
| `DrillSpot`, on the hall side of the vault door, see [[2026-12-26 130 Drill marker placed]]. The driller stands on the steel ramp in front, so tell Coding if the ramp changes | `DrillSpot` | (-17.3, 4.98, -18.34) | 1 x 1 x 1 |
| `GatherSpot`, where the crew gathers and readies up, behind the van, around the `SpawnLocation`, see [[2026-12-26 146 Gathering spot marker placed]]. The painted yellow ring shows it, see [[2026-12-26 152 Yellow ring at the gathering spot]]. Not used while the lobby is on ([[2026-12-26 242 Lobby switched on]]); stays until rooms are tested with real people. The menu also uses the `SpawnLocation`, so that always stays | `GatherSpot` | (34, 5.2, 68) | 14 x 10 x 14 |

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
