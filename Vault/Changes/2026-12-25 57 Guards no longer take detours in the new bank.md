# Guards no longer take detours in the new bank

Checked guards, manager and heist in the new lobby ([[2026-12-25 52 Real lobby built]]) and fixed one bug.

- **The bug:** guards took long detours between the lobby, office and staff hall, for example 106 studs instead of 56 from the lobby to the office. The manager's office has a wood floor and the rest is smooth plastic; Roblox's pathfinding splits the bank where the floor material changes.
- **The fix, in code:** `server/NavigationZone` puts one invisible zone over the map, so all floors count as the same. The map can use any floor material, nothing has to change there. It covers 400 x 400 studs around the middle of the map.
- Over 66 routes between 12 places, the total went from 6,552 to 5,911 studs and all were found. One route got longer: staff hall right side to lobby left side, 141 to 170.

## Tested in Play, one monkey moved by script

- Both guards and the manager reach all their points. A guard chased the monkey from the lobby through the counter gap into the office.
- The full heist with card and bag was won unseen, about 110 seconds from going in. Two other runs ended with the monkey caught or a scripted chase, as they should.

## Not tested

- By hand, more than one player in the new lobby, and speed on a phone.
