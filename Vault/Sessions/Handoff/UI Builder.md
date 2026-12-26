# UI Builder handoff

**Status 2026-12-25: the approved UI is switched on and playtested in Studio** ([[2026-12-25 85 Base UI switched on]], [[2026-12-25 92 Toolbar added]], [[2026-12-26 102 Texts for leaving]]). What is built, with pictures: [[Base UI Built]].

## Where things are
- `Game/src/client/Ui/` (start at `init.luau`), loaded from `init.client.luau`. Words and their spec: `HeistText.luau`, `Game/tests/HeistText.spec.luau` (13 of 13 pass).
- `Art/ui/build_sheets.py` makes the three sheets from the Figma art in `Art/ui/source/`. Their ids are at the top of `Ui/Icons.luau` and in `Art/assets.json` under `UiImages`. A changed sheet is a new upload and needs the creator's yes again.
- `GunCrosshair.luau` is Coding's file with my drawing in it.

## Next
1. The creator looks at the pictures and at my choices that differ from the drawings (listed in the Changes entry), and plays on a real phone.
2. Waiting for drawings: van panel, lose screen, final icons, "?" and "!" above heads, gamepad art.

## Testing tips
- Notched phone in the simulator: `user_mouse_input` needs +47 px in x and a `moveTo` first; clicks by `instance_path` do not arrive.
- The keyboard tool's controller buttons count as a keyboard and flip the UI to keyboard mode. For real controller input, open the Controller Emulator before Play (see [[Tool Notes]]).
- `screen_capture` leaves out Roblox's own screen elements, such as its toolbar.
- `SendAsync("/bag")` from `execute_luau` never returns: wrap it in `task.spawn`.
