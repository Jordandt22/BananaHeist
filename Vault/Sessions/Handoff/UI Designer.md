# UI Designer handoff

*Current state, 2026-12-25. Update in place; keep under 12 KB.*

## State

- Figma file **BananaHeist UI**: https://www.figma.com/design/kWSpiF1JQXYvJj9Z6MKKQk (key `kWSpiF1JQXYvJj9Z6MKKQk`), in jordandt22's Team. One page, "Look test - cartoon bank".
- **Third pass, simple style: the look is approved by the creator ("Approve it", 2026-12-25) for the in-heist and knocked-down screens.** The stand-in icons and the pieces not drawn are not approved. Frames: phone in-heist `14:16`, desktop in-heist `14:17`, desktop knocked down `14:18`. Dark see-through panels, Nunito, yellow accent, red for danger, block bars, over our lobby picture. Contents from [[Version 1 UI]]. Pictures in `UI/Mockups/look-test-03-*.png`. The creator asked for it through Ideas & Docs ("keeping it simplifying it and not forcing the theme ... look at deadseam's UI").
- After the approval the creator asked for the bag and stamina bars at the bottom left ([[2026-12-25 68 Bag and stamina move to bottom left]], written by Ideas & Docs). Done in frames `14:16` and `14:17`: phone at the left edge just above the thumbstick, computer in the bottom-left corner. Pictures replaced. Ideas & Docs told the UI Builder.
- Phone buttons, at the creator's request ([[2026-12-25 72 Phone buttons, aim where jump was, own jump button, monkey icons]], [[2026-12-25 73 Separate aim button and crosshair]], [[2026-12-25 74 Phone shoot button drawn, monkey on the jump button]]): six of our own under the right thumb: aim where Roblox's jump was, shoot above it, jump (monkey) left of it, crouch and sprint (monkeys), and the action button on its own above crouch. The creator approved the whole layout and the monkey icons as stand-ins ([[2026-12-25 75 Phone button layout approved]]). Open: question 11 (hiding Roblox's jump, Coding) and 12 (aim as tap switch or hold).
- UI Builder has written the six phone buttons to the layout (not run in the game yet) and already has the stand-in icons as files in `Art/ui/source/`, taken from Figma; it asked the creator before uploading them to Roblox. When final icons exist, tell UI Builder to swap them in.
- Coding's answers (2026-12-25): question 11 stays open until Coding tests hiding Roblox's jump button; aim is a tap switch on phones, decided by the creator ([[2026-12-25 79 Aim is a tap switch on phones]]). The gun is built ([[2026-12-25 76 Banana gun built, guard feet fixed]]); its crosshair has four states (normal, on target, blocked, reloading) and only the normal one is drawn (question 13).
- **The UI is in the game** ([[2026-12-25 85 Base UI switched on]], [[Base UI Built]], pictures in `UI/Built/`). It matches the frames closely. Missing drawings are listed in [[Base UI Plan]]. The toolbar was missed in the build; UI Builder has written it (gun slot only) and puts it in on its next Studio turn (question 14, answered). Nothing to draw unless the creator asks.
- Second pass (v2 frames `10:2`, `10:83`, win panel `11:2`): the win panel is liked and stays as it is; the creator wanted the in-heist screens reworked ([[2026-12-25 39 UI feedback, win panel liked]]). First pass (v1 `3:2`, `3:60`, `4:2`) is kept for comparison.
- Notes: [[UI Style and Figma Mockups]], [[Base UI Plan]]. Change entries: [[2026-12-25 35 UI look test mocked up in Figma]], [[2026-12-25 38 UI look test second pass, richer and textured]], [[2026-12-25 63 UI look test third pass, simple dark panels]], [[2026-12-25 64 Simple UI style approved]] (written by Ideas & Docs).

## Next

1. Asked the creator whether to draw the missing pieces next; wait for the answer.
2. Then: draw the pieces still missing in the same style (van panel: under the wanted stars, only near or in the van, creator approved; "?" and "!" marks, lose screen, the stamina bar's red run-empty state, gamepad), turn the pieces into Figma components, then the icon sheet (geometry in `Art/ui/`, checked at 24 px, creator approves), then tell the UI Builder.
3. Open questions in the Base UI Plan: 4, 5 and 7 are for Ideas & Docs (8 is answered), 6 for Coding, 2, 3 and 9 for the creator.

## Traps

- The frames are drawn by script with helper functions; there are no components yet. The third pass uses the variable collection "Simple HUD colours"; the second pass's shaded colours are typed in.
- See "Figma tool notes" in [[UI Style and Figma Mockups]] before scripting (variable-bound paints ignore opacity, how to put a picture in, screenshot size limit).
- The backdrop is a crop of `Maps/Lobby in game 2026-12-25.jpg` without its stand-in text. Do not take Studio for a new screenshot while Map Building is working; ask them.
- Game rules move fast: re-read the newest `Changes/` entries before drawing numbers. Bags: entry 32. Movement keys: entry 60.
- Before writing a Changes entry for an approval, list `Changes/` and read anything new: Ideas & Docs may already have logged it (they did for the simple look, entry 64).
- In Git Bash here `cp` asks before overwriting and silently keeps the old file; use `command cp -f`.
