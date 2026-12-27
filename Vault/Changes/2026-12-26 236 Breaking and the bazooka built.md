# Breaking and the bazooka built

By Coding, after the creator said "start on the breakable walls and glass" and "start on the bazooka". Tested alone in Play on a computer; an independent review of both found nothing serious and its smaller findings are fixed. In `Game/`, not committed. The next save of the place holds it.

## Works

- **Breaking:** the three wall sections, both teller counters (the long one with its whole glass wall), the windows, queue posts and two crates break into chunks and are whole again for the next heist. What lay on a broken counter, such as a peel or a body, drops to the floor. Guards find the way through a hole.
- **Glass:** a banana shot or a guard's bullet breaks one pane and goes no further. It breaks when the ball arrives.
- **Bazooka:** bought in the shop for $1,500 and back in `ShopConfig`. 2 rockets per heist. Key 3, D-pad up or its toolbar slot. The blast breaks everything breakable near it, knocks out guards and customers near it, and goes straight to 3 stars. The wall section or counter you aim at glows orange, only for you.
- **Lobby:** monkeys stand still while the crew gathers in a room, and can walk when the heist starts. The lobby is still switched off.

## Coding's choices, to tune by playing

- The blast reaches 9 studs, also through walls. A rocket flies at most 120 studs, 2 seconds between two rockets, heard by guards within 150 studs.
- The blast does not hurt players. The manager only puts his hands up, so his card still has to be stolen.
- A guard lying on a peel who is hit by a blast stays down. Leaving and coming back during a heist gives no new rockets.
- The bank windows do not glow: the creator named only wall sections and the counter. The tag `BazookaOnly` was taken off them.

## Stand-ins

- The bazooka is a plain yellow tube until the creator has said yes to its model (entry 225). The holding pose of 3D Modeling 1 fits.
- The sounds of glass, blast and rocket are Roblox's own.
- The tube stays level when you aim up or down.

## Not tested

Several players, a real phone, and the phone buttons of the bazooka. UI Builder tests the slot, crosshair and phone buttons next.

## Open for the creator

Should banana shots break the queue posts and crates too? Now only the bazooka does.
