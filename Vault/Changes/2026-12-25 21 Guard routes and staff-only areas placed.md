# Guard routes and staff-only areas placed

The creator approved two guards at the start and six staff-only rooms. The markers are in the cloud place Banana Heist, saved as Team Create **version 15**.

## New pieces

| Name | Parent | What |
|---|---|---|
| `BankMarkers` | `Workspace` | Folder for all markers |
| `Lobby` (points 1 to 4) | `BankMarkers.Patrols` | Tagged `GuardPatrol` |
| `StaffHall` (points 1 to 5) | `BankMarkers.Patrols` | Tagged `GuardPatrol`, goes into the security room |
| `Vault`, `SecurityRoom`, `StaffHall`, `ManagersOffice`, `TellerArea`, `BreakRoom` | `BankMarkers.StaffOnly` | Tagged `SuspiciousZone`, each with a `ZoneName` |

Positions are in [[Map Plan]]. Two guards now appear in the bank in every Play.

## Tested in Play (100 seconds, one player waiting outside)

- Both guards walked their full routes for three laps or more and stayed on patrol. Laps: lobby about 25 s, staff hall about 31 s.
- Longest unwatched stretch each lap: vault doorway about 21 s, alley side door about 26 s, counter gap about 14 s.
- The staff hall guard never had a view of the middle of the vault (one point tested, 8 studs inside the door).
- A player gets the right reason in each of the six rooms, and none in the lobby, front doorway, counter gap, alley or sidewalk.

Not tested: a player sneaking the whole route by hand, two or more players.
