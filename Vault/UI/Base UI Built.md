# Base UI built

What is in the game, and where it differs from the drawings. The plan and the open questions are in [[Base UI Plan]]; the look is in [[UI Style and Figma Mockups]]. Switched on in [[2026-12-25 85 Base UI switched on]]; health, ammo and star messages since [[2026-12-26 128 Health, ammo and star messages on screen]]; the drill panel since [[2026-12-26 132 Drill panel on screen]]; the peel's slot since [[2026-12-26 151 Peel slot on the toolbar]]; the lobby since [[2026-12-26 154 Lobby screen in the game]].

## Built in the game

| Part | How it works | Picture |
|---|---|---|
| Lobby | Before the heist: who is ready in the crew list, how many under the objective line, the button to be ready or cancel (only in the ring) and the countdown. Health, stamina and the toolbar show too; aim and shoot do not | ![[desktop-lobby-waiting.jpg]] ![[desktop-lobby-countdown.jpg]] ![[desktop-lobby-two-players.jpg]] ![[phone-lobby-waiting.jpg]] ![[phone-lobby-countdown.jpg]] ![[tablet-lobby-countdown.jpg]] ![[gamepad-lobby-waiting.jpg]] |
| Crew list | Bandana colour and name over a red health line, with a bag, a keycard or DOWN. Long names are shortened. Roblox's player list is hidden. | ![[desktop-four-players.jpg]] |
| Objective line | One goal at a time, and the van countdown | ![[desktop-get-in-van.jpg]] |
| Wanted stars | Hidden until the first star. Each new star shows a message under the objective line for 4 seconds | ![[desktop-two-stars-and-ammo.jpg]] |
| Suspicion | An arc on the side of the guard who is noticing you | ![[desktop-suspicion.jpg]] |
| Action prompt | Key and words, with a circle that fills while you hold | ![[desktop-action-prompt.jpg]] ![[gamepad-action-prompt.jpg]] |
| Health | Ten red blocks, bottom left, always; above the thumbstick on touch. At two blocks or fewer: red edge and a beating heart. DOWN when down | ![[desktop-low-health.jpg]] ![[phone-low-health.jpg]] |
| Stamina bar | Under your health, always ([[2026-12-26 142 Stamina bar stays on screen]]). Blue; blinks pale blue after running empty | ![[desktop-stamina-always.jpg]] ![[phone-stamina-always.jpg]] |
| Bag bar | Above your health, only while you fill a bag | |
| Ammo | On the toolbar slot, bigger beside it while the gun is out; on the shoot button on touch. Red at 2 or fewer | ![[gamepad-ammo.jpg]] |
| Guard health | A tag over a guard after a hit: one block per hit still needed, red on the last, then OUT. Within 60 studs and in view | ![[desktop-guard-hit.jpg]] ![[desktop-guard-out.jpg]] |
| Toolbar | Two slots. The banana gun has a yellow edge while it is out. The peel shows how many are left, dimmed with a red 0 at none; pressing it drops one. Key numbers only on a keyboard. Replaces Roblox's toolbar ([[2026-12-25 92 Toolbar added]]) | ![[desktop-peel-slot.jpg]] ![[desktop-no-peels-left.jpg]] ![[small-phone-peel-slot.jpg]] ![[small-phone-no-peels-left.jpg]] ![[phone-peel-slot.jpg]] ![[tablet-peel-slot.jpg]] ![[gamepad-peel-slot.jpg]] |
| Drill panel | Above the toolbar while you drill: percentage, twelve blocks and the heat bar. Yellow edge when you can cool it, red when it has overheated; then everyone close enough to restart it sees it. The button is in the panel, on touch it is the action button | ![[desktop-drill-cool.jpg]] ![[desktop-drill-overheated.jpg]] ![[phone-drill-cool.jpg]] ![[small-phone-drill-overheated.jpg]] ![[gamepad-drill-cool.jpg]] |
| Crosshair | White; yellow on a target, grey when something is in the way, faded while reloading | ![[desktop-gun-and-stamina.jpg]] |
| Control hints | Crouch, sprint and shift lock, on a keyboard only | |
| Phone buttons | Aim, shoot (only while the gun is out), jump, crouch, sprint and the action | ![[phone-in-heist.jpg]] ![[phone-gun-out.jpg]] ![[phone-filling-bag.jpg]] |
| Teammate who is down | A tag over them, also through walls | ![[phone-helping-up.jpg]] |
| Helping up | The prompt says who you are helping and that they get up with half health | ![[desktop-helping-up.jpg]] ![[desktop-being-helped.jpg]] |
| Knocked down | "You're down", who is helping and how far; also "Heist lost" when everyone is down, and "The crew left without you" while the van drives off | ![[small-phone-knocked-down.jpg]] ![[desktop-left-behind.jpg]] |
| Win panel | Bags, time and wanted level. No buttons | ![[phone-win-panel.jpg]] |

The line of text at the bottom of the pictures is for testing and only shows in Studio. The pictures are in `UI/Built/`; those from before version 2 lack the health bar, and those from before the peel show one toolbar slot. In the small-phone picture the name is made up, to test a long one.

## Not built

The win panel's Lobby button ([[2026-12-26 99 Lobby to version 2]]): after every heist the crew goes back to the lobby by itself. The "Crew spot" label above the ring: drawn, not approved.

Final icons, van panel, "?" and "!" above heads, lose screen, and gamepad art: none of them has an approved drawing.
