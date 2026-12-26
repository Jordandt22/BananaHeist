# Base UI switched on

The approved UI is in the game: the in-heist screen, the knocked-down view, the win panel and the six phone buttons. It replaces the placeholder text, stamina bar and touch buttons. What each part does and the pictures: [[Base UI Built]].

## Different from the drawings

These are UI Builder's choices, not yet seen by the creator:

- The win panel has no Play again or Lobby button, because the game starts over by itself and there is no lobby.
- The stars stay hidden until the first one.
- The van countdown is in the objective line; the van panel has no drawing yet.
- "Everyone is down. Heist lost" shows in the knocked-down view; the lose screen has no drawing yet.
- The stamina bar turns red when it has run empty.
- On a phone, a second action at the same time goes to the left of the first, and crouch and sprint get a yellow edge while active.
- Help up uses the old crouch arrow upside down.

## Changed during the playtest

- The tag over a teammate who is down is drawn on the screen layer. As a `BillboardGui` with `AlwaysOnTop` it did not show in Play.
- On a tablet the bag and stamina bars sit higher, clear of Roblox's bigger thumbstick.
- Smaller fixes: crosshair size, the paper grain and rosette on the win panel, and seams in the hold circle.

## Tested in Play (Studio)

- Desktop, a notched phone (844 x 390) and a small phone (667 x 375); the main screen also on a tablet and with the controller layout. The layout was measured on six phones and tablets: nothing overlaps or leaves the screen.
- All six phone buttons, pressed on the simulated phone: jump, crouch, sprint, aim on and off, shoot (only there while the gun is out) and a held action.
- Four players: crew list, bag icon, DOWN. Two players: the tag, also through walls, and helping up from start to finish.
- A won heist. Names of 21 characters.

## Not tested

A real phone, and pressing buttons on a real controller (the test tool's controller presses count as keyboard). The controller layout was only looked at.

## Open

`HeistMessageController` and `MovementHudController` are no longer loaded, but the files are still there.
