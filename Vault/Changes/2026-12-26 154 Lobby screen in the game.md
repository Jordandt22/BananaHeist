# Lobby screen in the game

The approved lobby and start look ([[2026-12-26 149 Lobby and start look approved]]) is in the game on top of Coding's rules ([[2026-12-26 153 Lobby and start in the game]]), place version 110. Coding's plain stand-in button no longer shows.

- **As drawn:** who is ready in the crew list, the ready count, "Ready up" and "You are ready / Cancel" above the toolbar, the round button on a phone, and the countdown.
- **Health, stamina and the toolbar** show before the heist too ([[2026-12-26 148 Lobby rules approved]]).
- **Icons:** the creator said yes to uploading the changed icon sheet (asset 103671056242572). It has a new tick and cross in the place of two pictures the game did not use.

**UI Builder's choices, not asked of the creator:**

- The aim and shoot buttons on a phone stay hidden until the heist starts. The gun's toolbar slot still takes the gun out, and then the crosshair and the big ammo number show, although you cannot shoot yet.
- No "Crew spot" label above the ring: it was not part of the approval.

**Tested in Play, no script errors:**

- Computer: ready, cancel, leaving the ring, the whole countdown into the heist, and back to the lobby after a lost heist.
- Small phone (also with four crew rows, three of them copies), notched phone and tablet, all simulated, by tapping. Cancelling by tap only on the small phone.
- Controller, through Studio's emulator: X makes you ready.
- Two players: each sees who is ready, and one cancelling stops the countdown for both.
- The drill panel, whose key is now drawn by the same code, looks the same with a controller. Not looked at again: its keyboard key.

**Not tested:** a real phone, three or four real players, the lobby after a won heist.

Pictures: [[Base UI Built]].
