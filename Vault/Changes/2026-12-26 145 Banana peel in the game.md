# Banana peel in the game

Coding built the banana peel by the creator's rules ([[2026-12-26 143 Banana peel rules approved]]): 2 per player per heist, dropped behind you, a guard who steps on it is down for 5 seconds and loses no health, players and customers walk over it.

## Coding's choices, not creator decisions (`PeelConfig`)

- Keys: 2, or R1 on a controller.
- It lands 3 studs behind you, or closer when there is a wall.
- A guard slips within 1.5 studs of its middle.
- A peel works once: it is gone after one guard slipped.
- A guard who was chasing or searching gets up and searches where he last saw you. Others go back to their patrol.
- Slipping makes no star and no noise for other guards.
- While he is on the floor, shots do not hurt him.

## Tested in Play, players moved by script

- The real key 2; quick double press drops only one; none left drops nothing; wall behind you; a new heist clears the floor and gives 2 back.
- Six chases with a running player and a peel dropped behind: the guard slipped in all six.
- Down for 5.05 seconds, health still 100, then walking and searching.
- Two guards at the same peel: only one slips.
- **Two players:** each has their own peels, both see the slip, and nobody can drop one while knocked down.
- No script errors.

## Open

- The peel is a plain yellow cross until its model is in the place, and the sounds are stand-ins.
- It has no toolbar slot and no phone button yet (UI Builder), so it cannot be used on a phone.
- Guards walk around things: one passed 3 studs from a peel because he went around the queue ropes.
- Not tested: a controller, three or four players.
