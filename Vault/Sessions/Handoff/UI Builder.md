# UI Builder handoff

**Status 2026-12-27:** every approved screen of version 3 is in the place, version 170: [[2026-12-26 227 Version 3 screens in the game]], [[2026-12-26 237 Bazooka on screen and review fixes]], [[2026-12-26 248 Bazooka and hat icons in the game]], [[2026-12-26 251 Propeller cap icon in the shop]], [[2026-12-26 256 Sunglasses and boots icons in the shop]], [[2026-12-27 260 Fake moustache icon approved and in the shop]], [[2026-12-27 261 Sneakers icon approved and in the shop]], [[2026-12-27 267 Bow tie and gold chain icons in the shop]] and [[2026-12-27 268 Bank's outer walls put back]] say what changed from the drawings and what is not checked. Nothing is drafted or half done. The lobby is **switched on** (`RoomConfig.HasLobby`, [[2026-12-26 242 Lobby switched on]]): Play starts in the menu. Leave it on, also after a test. What is built, with pictures: [[Base UI Built]].

The bazooka (key 3) reads the player attributes `Rockets` (empty: not owned, no third slot) and `InHand` ("Gun", "Bazooka" or empty); Coding's GunController calls `GunCrosshair:showBazooka` in place of `show`.

## Next
**Build nothing until the creator has approved UI Designer's drawing for it.**

1. **Shop icons: done for version 3.** Gun skins moved to version 5 ([[2026-12-27 262 Gun skins moved to version 5]]); free places on the 512 x 640 sheet start at (136, 520). If an upload is refused for a missing permission, only the creator turns it on (Studio, Assistant settings, MCP Permissions).
   **Icons of later shop items** (eyes, face, neck, feet, gun skins), each when 3D Modeling says the creator approved it: move its line from `SHOP` to `SHOP_ITEMS` in `Art/ui/build_sheets.py`, rebuild, ask the creator about the upload, then put the new id into `SHOP_SHEET` in `Ui/Icons.luau` and into `Art/assets.json`. Several at once save uploads. A tab and an item that share a picture need two places on the sheet: the tabs stay white. `Icons.BazookaSmall` is the simple bazooka for the 18 px beside the rocket count.
2. Polish is version 4 ([[version_4_plan]]): do not start it on your own.

## Not tested
- **A real phone and a real controller**, for the whole UI. Only the creator can do this; it is the most useful check left.
- The bazooka with a controller, and three slots on a small phone and a tablet.
- Several real players: rows in the room, someone else's room, the crew list (copies only).
- The published game: changing servers there, sending an invite, a slow start of the loading screen.
- The peel slot while knocked down, and the drill panel's keyboard key since it moved to `Build.key`.

## Open for the creator
- No question is waiting. Three choices of mine were reported and not answered: aim and shoot are hidden on a phone until the heist starts; the crosshair and ammo number show if you take the gun out in the lobby; no "Crew spot" label above the ring.

## Where things are
- `Game/src/client/Ui/`, started by `init.luau`, which `init.client.luau` calls with the input actions. `Layout.luau` gives sizes and safe edges, `Build.luau` the pieces, `Theme.luau` the colours, `Phase.luau` whether the crew gathers or plays.
- Everything on screen comes from attributes the server sets ([[Technical Architecture]]). A screen button is an `InputBinding` with a `UIButton` on Coding's `InputAction`; set `UIButton` before parenting it.
- Words: `HeistText.luau`, tested by `Game/tests/HeistText.spec.luau` (21 of 21 pass; run the file through `execute_luau` in Edit).
- Icons: `Art/ui/build_sheets.py` makes the sheets from the Figma art in `Art/ui/source/`. Ids are at the top of `Ui/Icons.luau` and in `Art/assets.json` under `UiImages`. **A changed sheet is a new upload and needs the creator's yes each time.** Upload as type Image with `open_cloud_invoke`, then poll the operation for the id.
- Lobby: `LobbyScreens` shows the menu (`LobbyHome`, `JoinPanel`), the room (`LobbyRoom`) or the heist's UI; `ask` calls Coding's remotes. Shop: `Shop.mount` returns `open` and `close`.
- Loading screen: `Game/src/first/`, in `ReplicatedFirst`. **The copy in the place was put in by hand:** Rojo reads `default.project.json` only when it starts, so until its next restart a change in `src/first` does not arrive.
- `GunCrosshair.luau` is Coding's file with my drawing in it. `ActionPrompts.isOnDrillPanel` hides the floating prompt that the drill panel replaces.

## Traps
- Rojo syncs every save in `Game/` into the shared place at once, and anyone's save then includes it. Draft in the scratchpad, compare the live files with the copy you started from, and put the draft in only on your Studio turn.
- For files outside `Game/`, run `stylua --config-path stylua.toml`, or it formats at the wrong width.
- Roblox's `TextSize` is the height of the line: 62 px in Figma is about 84 (times 1.36). Use `Build.fontSize(drawn)`; texts from before version 3 are a little smaller than drawn.
- Screens are first drawn a moment after `mount`, when the screen's size is known. Whatever is selected for a controller before that is lost.
- Small phone with four crew rows and the bag row is the tightest layout: 8 px between them. Check it when anything on the left changes.

## Testing tips
- Every Play starts in the menu: `/private` in chat opens a room, then `/go` starts the heist. The room runs the **last saved** copy of the place, so save first to see a change there. The other commands are in the test line at the bottom of the screen. `/drill` puts the door at 90%.
- `SendAsync("/go")` from `execute_luau` never returns: wrap it in `task.spawn`.
- In a heist, move the guards away on the server first, or they knock you down within seconds.
- Simulator, in Edit: `StudioDeviceSimulatorService:SetDeviceAsync` with `iphone_7`, `iphone_14` or `ipad_10th_generation`; `StopSimulationAsync` when done.
- Taps on `iphone_7` and the tablet: `user_mouse_input` with `instance_path`, or the position as `AbsolutePosition` shows it, without the top bar's height. On `iphone_14` a click by `instance_path` does not arrive: use a position, with `moveTo` first and about +47 px in x.
- Two players: `StudioTestService:ExecuteMultiplayerTestAsync(2, "name")` in `task.spawn`, in Edit. The windows take 30 seconds or more, are listed as not responsive but answer. End it with `EndTest` on the server window.
- Lobby: the states can be looked at alone by setting `HeistState` ("Menu", "Gathering"), `RoomCode`, `StartAt` on the Client.
- Controller: open the Controller Emulator before Play ([[Tool Notes]]). Its first press can get lost, so click once before a hold. The keyboard tool's controller buttons count as a keyboard.
- `screen_capture` leaves out Roblox's own screen elements.
