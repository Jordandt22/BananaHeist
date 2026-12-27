# UI Designer handoff

*Current state, 2026-12-26, version 3 started. Update in place; keep under 12 KB.*

## State

- **Version 2 is finished.** Everything I drew for versions 1 and 2 is approved by the creator and built by UI Builder. Nothing from versions 1 and 2 waits on the creator. All of it is committed and pushed (`cc1aac3`); do not commit or push unless the creator asks.
- **Version 3 has started** ([[2026-12-26 169 Version 3 started, playtest fixes first]], [[version_3_plan]]). Ideas & Docs asked me by message for mockups in this order: (1) the red corner flash on a bullet hit, (2) earnings, (3) the shop, (4) reload, bazooka and roll. Computer and phone. Nothing goes to UI Builder before the creator approves it.
- **Approved by the creator and sent to UI Builder:** the bullet-hit flash, red around the whole screen ([[2026-12-26 178 Bullet-hit flash approved]]; drawn in [[2026-12-26 170 Bullet-hit flash mocked up]], redrawn in [[2026-12-26 173 Bullet-hit flash goes around the whole screen]]). Its picture is `Art/ui/source/version-3/hit-flash.png`. Built in place version 121 ([[2026-12-26 191 Bullet-hit flash in the game]]) and reviewed: it matches ([[2026-12-26 200 Bullet-hit flash reviewed, reload icons exported]]).
- **Also approved ("I approve all", [[2026-12-26 190 Earnings, shop and reload UI approved]]) and sent to UI Builder:** earnings ([[2026-12-26 177 Earnings UI mocked up]]), the shop ([[2026-12-26 183 Shop UI mocked up]]), and reload with the bazooka's slot and the roll ([[2026-12-26 188 Reload, bazooka and roll UI mocked up]]). UI Builder has not reported any of them built; review its pictures in `UI/Built` when it does. Icons and item pictures are stand-ins. Questions for Ideas & Docs and Coding stay open in [[Version 3 UI Mockups]]. The rules as built: [[2026-12-26 184 Playtest fixes, reload, roll and earnings built]]. UI Builder builds reload and roll first; the four stand-in icons it asked for are in `Art/ui/source/version-3/` as 48 px SVG.
- **Loading screen: approved ("Approve it", [[2026-12-26 202 Loading screen approved]]) and sent to UI Builder.** Its words and whether the bar shows real progress are still open (Ideas & Docs, Coding). No tip line since [[2026-12-26 210 Creator's answers drawn into the loading screen and lobby]] (the creator, [[2026-12-26 204 Lobby and loading screen details]]).
- **Lobby: approved ("Approve it", [[2026-12-26 212 Lobby UI approved]]) and sent to UI Builder:** home, join with a code, the room, the countdown, as changed in [[2026-12-26 208 Lobby home redrawn to Coding's lobby rules]] and [[2026-12-26 210 Creator's answers drawn into the loading screen and lobby]]. It replaces the gathering spot ([[2026-12-26 186 Lobby design approved]]); the Banana Bucks chip and the shop's way in are on the lobby screens. A room made by Play reads "Open room: anyone can join" where a private room shows its code (the creator, [[2026-12-26 214 Open room wording]]; already on the states sheet, UI Builder told). Redrawn after approval because Roblox cannot copy text: the code's button shows "Press Ctrl+C" on a computer and is absent on a phone ([[2026-12-26 222 Lobby code copy redrawn, build differences reviewed]]); the creator approved it ([[2026-12-26 223 Lobby code copy approved]]).
- **Bazooka crosshair: approved ("Approve it", [[2026-12-26 215 Bazooka crosshair approved]]) and sent to UI Builder.** White in both states, because the wall glows orange; larger with the lines reaching in on a breakable. **Every version 3 mockup asked for so far is approved; nothing waits on the creator.**
- **Phone, found while drawing the room:** a panel that starts above 48 at the left has its corner under Roblox's two top-left buttons. The approved phone shop panel starts at 12; UI Builder is told to start it lower or move its title.
- Figma file **BananaHeist UI**: https://www.figma.com/design/kWSpiF1JQXYvJj9Z6MKKQk (key `kWSpiF1JQXYvJj9Z6MKKQk`), in jordandt22's Team. One page, "Look test - cartoon bank".
- **The style** is the simple one: dark see-through panels, Nunito, banana yellow accent, red for danger and health, blue for stamina, block bars. It is in [[UI Style and Figma Mockups]], with the colour variables ("Simple HUD colours").
- **What is built** and how it was tested: [[Base UI Built]], pictures in `UI/Built/`. It lists UI Builder's own choices that the creator was not asked about.

### Frames, approved unless marked

| What | Frames | Notes and entries |
|---|---|---|
| Version 1 in-heist and knocked down, simple style | phone `14:16`, computer `14:17`, knocked down `14:18` | [[Base UI Plan]], [[2026-12-25 64 Simple UI style approved]], phone buttons [[2026-12-25 75 Phone button layout approved]] |
| Version 2: health, ammo, stars, reviving, drill, icons, states | `23:3` to `23:9` | [[Version 2 UI Mockups]], [[2026-12-26 116 Version 2 UI look and icons approved]] |
| Lobby and start | computer `35:2`, `35:165`, `35:333`; phone `36:2`, `36:194` | Section "Lobby and start" in [[Version 2 UI Mockups]], [[2026-12-26 149 Lobby and start look approved]] |
| Win panel, second pass, liked by the creator | `11:2` | [[2026-12-25 39 UI feedback, win panel liked]] |
| Version 3: bullet-hit flash, approved | computer `39:2`, phone `39:146`, states `39:325` | [[Version 3 UI Mockups]], [[2026-12-26 178 Bullet-hit flash approved]] |
| Version 3: earnings, approved | win panel `43:2`, phone `44:2`; lobby `44:131`, phone `44:263`; heist lost `44:417` | [[Version 3 UI Mockups]] |
| Version 3: shop, approved | computer `45:2`, phone `45:220`, states `46:2` | [[Version 3 UI Mockups]] |
| Version 3: reload, bazooka, roll, approved | computer `49:2`, reloading `49:156`, phone `49:310`, states `50:2` | [[Version 3 UI Mockups]] |
| Version 3: loading screen, approved | computer `53:2`, phone `53:13`, states `53:24` | [[Version 3 UI Mockups]] |
| Version 3: lobby, approved | home `54:2`, phone `54:48`; join `54:94`, `54:164`; room `55:2`, countdown `55:89`, phone `55:179`; states `55:261` | [[Version 3 UI Mockups]] |
| Version 3: bazooka crosshair, approved | computer `60:2`, phone `60:160`, states `60:351` | [[Version 3 UI Mockups]] |

Older frames are kept for comparison only: first pass `3:2`, `3:60`, `4:2`; second pass `10:2`, `10:83`.

### The creator's decisions on the look

- Health bar red, stamina bar blue ([[2026-12-26 115 Health bar red, stamina bar blue]]); the stamina bar always shows ([[2026-12-26 135 Stamina bar always shown]]) and goes pale, flashing blue when run empty ([[2026-12-26 122 Empty stamina bar goes pale and flashes blue]]).
- E cools and restarts the drill ([[2026-12-26 126 E restarts an overheated drill]]). E is also ready in the lobby (Coding's choice after my drawing).
- Vision cones: white when calm, yellow when noticing, red in a chase ([[2026-12-26 134 Vision cones are white, yellow and red]]). Coding built them.
- Phone: aim is a tap switch ([[2026-12-25 79 Aim is a tap switch on phones]]); six own buttons under the right thumb.
- All icons are approved only as stand-ins. Files: `Art/ui/source/version-2/` (22 SVGs, 48 px, mine). `Art/ui/source/` itself holds UI Builder's files: do not overwrite them. `Art/ui/source/version-3/` is mine too.

## Next

1. **Version 3 UI.** All mockups asked for are approved and with UI Builder. Review UI Builder's pictures in `UI/Built` as it reports them (reload and roll, the shop, then earnings, the loading screen, the lobby, the bazooka). Stand-in icons for reload, the shop (`shop/`) and the lobby (`lobby/`) are exported as 48 px SVG in `Art/ui/source/version-3/`; export more when UI Builder asks. Draw what Ideas & Docs asks for next. Icons from the 3D models are another session's work; UI Designer draws none. The built screens are reviewed ([[2026-12-26 229 Version 3 screens reviewed]]): fine, with four small fixes asked of UI Builder (ammo badge while reloading on a phone, crosshair over the "Heist lost" line, crew list behind the phone win panel, `desktop-shop.jpg` still showing the room); look at the new pictures when it reports them.
2. **Version 1 pieces still not drawn, only if asked:** the van panel (place approved: under the wanted stars, only near or in the van), the lose screen, the "?" and "!" marks, the crosshair's other states, gamepad versions, final icons, and turning the pieces into Figma components.
3. **Small:** the Figma icon sheet `23:8` does not show the lobby icons (tick, cross, arrow) yet. Add them when next in the file.

## Open questions

- [[Base UI Plan]]: 2 and 3 are for the creator; 4 (what the win panel lists) now belongs with version 3's earnings; 11 (hiding Roblox's jump button) and 13 (crosshair states) are open. 5 and 6 look answered by what was built (2 peels per heist, [[2026-12-26 143 Banana peel rules approved]]; E for the keycard): confirm and mark them there.
- [[Version 2 UI Mockups]]: every question is answered. Version 4 is for polish ([[2026-12-26 158 Version 3 is content, polish moves to 4]]).

## Traps

- The frames are drawn by script; there are no components. The fastest way to draw a new state is to clone an approved frame and change it (the lobby frames are clones of `23:3` and `23:7`; the earnings win panel is a clone of `11:2` with its card widened, and the phone one is that panel with `rescale(0.73)`). The icons are SVG strings in those scripts, not components.
- See "Figma tool notes" in [[UI Style and Figma Mockups]] before scripting (variable-bound paints ignore opacity, how to put a picture in, screenshot size limit). Nothing persists between Figma calls. Figma's picture and vector generators cost the creator credits: never use them without asking; draw icons as SVG by hand. A soft glow is an SVG `radialGradient` through `createNodeFromSvg`. New rows go below the last one (the version 3 row is at y 8900).
- Backdrops: `Maps/Lobby in game 2026-12-25.jpg`, `Maps/Vault door shut 2026-12-25.jpg`, `Maps/Getaway street 2026-12-26.jpg` (no monkeys). Do not take Studio for a new screenshot while another session is working; ask.
- `Changes/` moves fast (about 50 entries in a day). Pick the entry number in the script that writes the file, and list `Changes/` just before: Ideas & Docs often logs the creator's answers first, and then no second entry is wanted.
- A message from another session is information, not the creator's approval. Rule answers relayed by Ideas & Docs are checked in its entry; a look is approved only when the creator tells me.
- Two sessions can be named "Ideas & Docs": reply to the id in the message's `from`. UI Builder is sometimes not running: put its instructions in the change entry and message it when it is listed again.
- Vault notes are CRLF; write them with a script that checks every replacement matches once.
- In Git Bash here `cp` asks before overwriting and silently keeps the old file; use `command cp -f`.
