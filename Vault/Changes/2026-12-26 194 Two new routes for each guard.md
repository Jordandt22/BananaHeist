# Two new routes for each guard

The creator, on the map below: "Place the routes". Placed in version 120, for the random guard routes in [[version_3_plan]].

![[guard_routes-v1.png]]

**New pieces:** Folders `B` and `C` in `Workspace.BankMarkers.Patrols.Lobby` and in `Workspace.BankMarkers.Patrols.StaffHall`, holding invisible parts named 1, 2, 3... like the existing ones. Today's points did not move; they are route A.

| Route | Points (X, Z) | Lap |
|---|---|---|
| `Lobby.B`, break room and right side | (30, 0), (27, 16), (27, 34), (-13, 34), (-13, 16), (24, 16) | about 30 s |
| `Lobby.C`, behind the counter and left side | (-42, 13), (-21, 2), (14, 0), (-21, 2), (-27, 16), (-13, 16), (-13, 34), (-27, 34) | about 37 s |
| `StaffHall.B`, hall and manager's office | (40, -12), (0, -12), (-39, -12), (-39, 2), (-39, -12), (0, -12) | about 34 s |
| `StaffHall.C`, security room and side door | (10, -26), (40, -27), (27, -27), (27, -12), (42, -12), (-5, -12), (27, -12) | about 35 s |

**In the game:** Coding's code gives each guard one of its three routes at random at the start of every heist. One route for the whole heist is Coding's choice, not a creator decision.

**Checked in Play:** real guards walked each new route for almost three laps or more, and the burly guard walked each for a full lap. Every point was reached in order and nobody got stuck. The new starting points cannot be seen from the front doors.

**Not measured:** how long the vault door, side door and counter gap go unwatched on the new routes. How hard they feel is for the creator to judge by playing.

**Also in version 120:** the five `Glass` parts of the glass wall are solid, as Coding asked. Until the breaking is built they stop every shot and bullet; guards see through them.
