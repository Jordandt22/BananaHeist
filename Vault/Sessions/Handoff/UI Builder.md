# UI Builder handoff

**Status 2026-12-26: the approved UI, with version 2's health, ammo, stars, helping up, drill panel, peel slot and lobby, is in the game and playtested in Studio** ([[2026-12-25 85 Base UI switched on]], [[2026-12-25 92 Toolbar added]], [[2026-12-26 102 Texts for leaving]], [[2026-12-26 128 Health, ammo and star messages on screen]], [[2026-12-26 132 Drill panel on screen]], [[2026-12-26 142 Stamina bar stays on screen]], [[2026-12-26 151 Peel slot on the toolbar]], [[2026-12-26 154 Lobby screen in the game]]). What is built, with pictures: [[Base UI Built]].

## Where things are
- `Game/src/client/Ui/` (start at `init.luau`), loaded from `init.client.luau`. Words and their spec: `HeistText.luau`, `Game/tests/HeistText.spec.luau` (21 of 21 pass).
- `Art/ui/build_sheets.py` makes the three sheets from the Figma art in `Art/ui/source/`. Their ids are at the top of `Ui/Icons.luau` and in `Art/assets.json` under `UiImages`. A changed sheet is a new upload and needs the creator's yes again.
- `GunCrosshair.luau` is Coding's file with my drawing in it.

## Next
Version 2 has started ([[version_2_plan]], [[2026-12-26 110 Version 1 playtested, version 2 started]]). **Build nothing new until the creator has approved UI Designer's mockups for it.**
1. Everything with an approved drawing is built. The rest, without one, is in [[Base UI Built]].
2. Version 1 polish is for version 3: do not start it on your own.
3. Still open: a test on a real phone.

## Lobby
- `Ui/Lobby.luau`; `Ui/Phase.luau` says whether the crew gathers or plays. Every Play now starts in the lobby: `/go` in chat starts the heist.
- Text drawn at 62 px in Figma is `TextSize` 84 in Roblox: there it is the height of the line (times 1.36). Only the countdown number is corrected for it.

## Drill panel
- `Ui/DrillPanel.luau` draws it from what the server publishes ([[Technical Architecture]]). `ActionPrompts.isOnDrillPanel` hides the floating prompt that the panel replaces.
- Testing: move the guards away on the server first, or they knock you down within seconds. `/drill` puts the door at 90%.

## Testing tips
- Small phone, four crew rows and the bag row is the tightest layout: 8 px between them. Check it when anything on the left changes.
- Tablet id for the simulator: `ipad_10th_generation`. Two players: `StudioTestService:ExecuteMultiplayerTestAsync(2, "name")` in `task.spawn`; the windows take about 30 seconds.
- `user_mouse_input` on a simulated phone: give the position without the top bar's height (as `AbsolutePosition` shows it).
- The first press in the Controller Emulator window can get lost: click once before a hold.
- Notched phone in the simulator: `user_mouse_input` needs +47 px in x and a `moveTo` first; clicks by `instance_path` do not arrive.
- The keyboard tool's controller buttons count as a keyboard and flip the UI to keyboard mode. For real controller input, open the Controller Emulator before Play (see [[Tool Notes]]).
- `screen_capture` leaves out Roblox's own screen elements, such as its toolbar.
- `SendAsync("/bag")` from `execute_luau` never returns: wrap it in `task.spawn`.
