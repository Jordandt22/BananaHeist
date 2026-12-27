# Base UI built

What is in the game, and where it differs from the drawings. The plan and the open questions are in [[Base UI Plan]]; the look is in [[UI Style and Figma Mockups]]. Switched on in [[2026-12-25 85 Base UI switched on]]; health, ammo and star messages since [[2026-12-26 128 Health, ammo and star messages on screen]]; the drill panel since [[2026-12-26 132 Drill panel on screen]]; the peel's slot since [[2026-12-26 151 Peel slot on the toolbar]]; the lobby since [[2026-12-26 154 Lobby screen in the game]]; the bullet-hit flash since [[2026-12-26 191 Bullet-hit flash in the game]]; reload, roll, earnings, loading screen, shop and the new lobby since [[2026-12-26 227 Version 3 screens in the game]]; the bazooka since [[2026-12-26 237 Bazooka on screen and review fixes]].

## Built in the game

| Part | How it works | Picture |
|---|---|---|
| Lobby behind the van | Not in use since [[2026-12-26 242 Lobby switched on]]; comes back if the new lobby is switched off. Before the heist: who is ready in the crew list, how many under the objective line, the button to be ready or cancel (only in the ring) and the countdown. Health, stamina and the toolbar show too; aim and shoot do not | ![[desktop-lobby-waiting.jpg]] ![[desktop-lobby-countdown.jpg]] ![[desktop-lobby-two-players.jpg]] ![[phone-lobby-waiting.jpg]] ![[phone-lobby-countdown.jpg]] ![[tablet-lobby-countdown.jpg]] ![[gamepad-lobby-waiting.jpg]] |
| Crew list | Bandana colour and name over a red health line, with a bag, a keycard or DOWN. Long names are shortened. Roblox's player list is hidden. | ![[desktop-four-players.jpg]] |
| Objective line | One goal at a time, and the van countdown | ![[desktop-get-in-van.jpg]] |
| Wanted stars | Hidden until the first star. Each new star shows a message under the objective line for 4 seconds | ![[desktop-two-stars-and-ammo.jpg]] |
| Suspicion | An arc on the side of the guard who is noticing you | ![[desktop-suspicion.jpg]] |
| Action prompt | Key and words, with a circle that fills while you hold | ![[desktop-action-prompt.jpg]] ![[gamepad-action-prompt.jpg]] |
| Health | Ten red blocks, bottom left, always; above the thumbstick on touch. At two blocks or fewer: red edge and a beating heart. DOWN when down | ![[desktop-low-health.jpg]] ![[phone-low-health.jpg]] |
| Bullet-hit flash | Red around the whole screen when a guard's bullet hits you, under everything else on screen. Fades in half a second; a new hit starts it again. The pictures hold it at full strength | ![[desktop-hit-flash.jpg]] ![[phone-hit-flash.jpg]] ![[small-phone-hit-flash.jpg]] ![[tablet-hit-flash.jpg]] |
| Stamina bar | Under your health, always ([[2026-12-26 142 Stamina bar stays on screen]]). Blue; blinks pale blue after running empty | ![[desktop-stamina-always.jpg]] ![[phone-stamina-always.jpg]] |
| Bag bar | Above your health, only while you fill a bag | |
| Ammo | Shots in the gun and spare ("6 / 6"): beside the toolbar slot while the gun is out, on the shoot button on touch. Red at 2 or fewer. A ring around the crosshair (and the shoot button) fills while reloading; Reload has its own button on touch | ![[desktop-reloading.jpg]] ![[phone-reloading.jpg]] ![[gamepad-ammo.jpg]] |
| Roll | The crouch hint and the crouch button turn into Roll while you sprint. The sprint button lights up while it is on | ![[phone-roll-and-reload.jpg]] |
| Guard health | A tag over a guard after a hit: one block per hit still needed, red on the last, then OUT. Within 60 studs and in view | ![[desktop-guard-hit.jpg]] ![[desktop-guard-out.jpg]] |
| Toolbar | Two slots, and a third for who owns the bazooka. The weapon that is out has a yellow edge. The peel shows how many are left, dimmed with a red 0 at none; pressing it drops one. Key numbers only on a keyboard. Replaces Roblox's toolbar ([[2026-12-25 92 Toolbar added]]) | ![[desktop-peel-slot.jpg]] ![[desktop-no-peels-left.jpg]] ![[small-phone-peel-slot.jpg]] ![[small-phone-no-peels-left.jpg]] ![[phone-peel-slot.jpg]] ![[tablet-peel-slot.jpg]] ![[gamepad-peel-slot.jpg]] |
| Bazooka | Rockets left on its slot, beside the toolbar and on the phone's shoot button; red and dimmed at 0. Its own crosshair, larger on something it can break, faded while it cannot fire | ![[desktop-bazooka.jpg]] ![[desktop-bazooka-fired.jpg]] ![[phone-bazooka.jpg]] ![[phone-bazooka-empty.jpg]] New icon since [[2026-12-26 248 Bazooka and hat icons in the game]]: ![[desktop-bazooka-icon.jpg]] ![[phone-bazooka-icon.jpg]] |
| Drill panel | Above the toolbar while you drill: percentage, twelve blocks and the heat bar. Yellow edge when you can cool it, red when it has overheated; then everyone close enough to restart it sees it. The button is in the panel, on touch it is the action button | ![[desktop-drill-cool.jpg]] ![[desktop-drill-overheated.jpg]] ![[phone-drill-cool.jpg]] ![[small-phone-drill-overheated.jpg]] ![[gamepad-drill-cool.jpg]] |
| Crosshair | White; yellow on a target, grey when something is in the way, faded while reloading | ![[desktop-gun-and-stamina.jpg]] |
| Control hints | Crouch, sprint and shift lock, on a keyboard only | |
| Phone buttons | Aim, shoot (only while the gun is out), jump, crouch, sprint and the action | ![[phone-in-heist.jpg]] ![[phone-gun-out.jpg]] ![[phone-filling-bag.jpg]] |
| Teammate who is down | A tag over them, also through walls | ![[phone-helping-up.jpg]] |
| Helping up | The prompt says who you are helping and that they get up with half health | ![[desktop-helping-up.jpg]] ![[desktop-being-helped.jpg]] |
| Knocked down | "You're down", who is helping and how far; also "Heist lost" when everyone is down, and "The crew left without you" while the van drives off | ![[small-phone-knocked-down.jpg]] ![[desktop-left-behind.jpg]] |
| Win panel | Bags, time, wanted level, what each earns and what you have now. Without a save the pay is left out. No buttons. A lost heist says that nothing was earned | ![[desktop-win-pay.jpg]] ![[phone-win-pay.jpg]] ![[desktop-heist-lost.jpg]] |
| Loading screen | When joining and when changing servers ("Driving to the bank..."). The bar shows real steps; gone after 20 seconds at the latest | ![[desktop-loading.jpg]] |
| Menu | Play, Private room, Join with a code, Shop. The game starts here | ![[desktop-menu.jpg]] ![[phone-menu.jpg]] |
| Join with a code | Six boxes; cleans up a pasted code; a red line when it fails | ![[desktop-join-code.jpg]] ![[phone-join-wrong-code.jpg]] |
| Room | Code or "Open room", crew, bank, Invite, Leave, Shop, Ready up, then the countdown with Cancel | ![[desktop-room.jpg]] ![[desktop-room-countdown.jpg]] ![[small-phone-room.jpg]] ![[tablet-room.jpg]] ![[gamepad-room.jpg]] |
| Shop | Seven tabs, cards, a preview on your monkey (gear: its icon), one button that buys, wears or takes off. A bazooka you own shows "2 shots each heist" beside its picture | ![[desktop-shop.jpg]] ![[desktop-shop-menu.jpg]] ![[phone-shop.jpg]] ![[phone-shop-gear.jpg]] ![[small-phone-shop.jpg]] ![[tablet-shop.jpg]] ![[gamepad-shop.jpg]] Icons from the models since [[2026-12-26 248 Bazooka and hat icons in the game]]: ![[desktop-shop-item-icons.jpg]] ![[phone-shop-item-icons.jpg]] ![[desktop-shop-sunglasses.jpg]] ![[desktop-shop-boots.jpg]] ![[phone-shop-boots.jpg]] ![[desktop-shop-moustache.jpg]] ![[desktop-shop-sneakers.jpg]] ![[phone-shop-moustache.jpg]] ![[phone-shop-sneakers.jpg]] ![[desktop-shop-gold-chain.jpg]] ![[phone-shop-neck.jpg]] |

The line of text at the bottom of the pictures is for testing and only shows in Studio. The pictures are in `UI/Built/`; those from before version 2 lack the health bar, and those from before the peel show one toolbar slot. In the small-phone picture the name is made up, to test a long one.

## Not built

The win panel's Lobby button ([[2026-12-26 99 Lobby to version 2]]): after every heist the crew goes back to the lobby by itself. The "Crew spot" label above the ring: drawn, not approved.

Final icons, van panel, "?" and "!" above heads, lose screen, and gamepad art: none of them has an approved drawing.
