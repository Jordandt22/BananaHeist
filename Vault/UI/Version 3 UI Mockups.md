# Version 3 UI mockups

**Status (2026-12-26): the creator approved the bullet-hit flash ("the red flash is approved", [[2026-12-26 178 Bullet-hit flash approved]]) and it is built ([[2026-12-26 191 Bullet-hit flash in the game]]) and reviewed: it matches ([[2026-12-26 200 Bullet-hit flash reviewed, reload icons exported]]). The creator approved earnings, the shop, and reload with the bazooka and the roll ("I approve all", [[2026-12-26 190 Earnings, shop and reload UI approved]]) and they are sent to UI Builder. The creator approved the loading screen ("Approve it", [[2026-12-26 202 Loading screen approved]]) and it is sent to UI Builder. The creator approved the lobby ("Approve it", [[2026-12-26 212 Lobby UI approved]]) and it is sent to UI Builder. Its home was redrawn to Coding's rules ([[2026-12-26 208 Lobby home redrawn to Coding's lobby rules]]). The creator approved the bazooka's crosshair ("Approve it", [[2026-12-26 215 Bazooka crosshair approved]]) and it is sent to UI Builder. Every version 3 mockup asked for so far is approved.** Ideas & Docs asked for the version 3 mockups by message after the creator started version 3 ([[2026-12-26 169 Version 3 started, playtest fixes first]]), in this order: the red flash on a bullet hit, earnings, the shop, then reload, the bazooka and the roll. The contents come from [[version_3_plan]]. The style is the approved simple one ([[UI Style and Figma Mockups]]).

Figma file: https://www.figma.com/design/kWSpiF1JQXYvJj9Z6MKKQk (same file and page as the earlier mockups; the version 3 row is under the lobby frames).

## Hit by a bullet: the red flash

The creator's playtest note: "Getting hit by a bullet should make the screen flash red in the corners" ([[2026-12-26 168 Version 2 playtest notes]]). Logged in [[2026-12-26 170 Bullet-hit flash mocked up]]. The first drawing had red in the four corners only. The creator on seeing it: "It should be more than just the corner, have it around the screen as well" ([[2026-12-26 173 Bullet-hit flash goes around the whole screen]]). The frames and pictures now show that.

| Frame | Node | Picture |
|---|---|---|
| ver3 / Desktop / Hit by a bullet (1280 x 720) | `39:2` | ![[version-3-hit-flash-desktop.png]] |
| ver3 / Phone / Hit by a bullet (844 x 390) | `39:146` | ![[version-3-hit-flash-phone.png]] |
| ver3 / Hit flash: how it fades | `39:325` | ![[version-3-hit-flash-states.png]] |

The frames are copies of the approved `23:3` and `23:6` with one new layer; no HUD piece is changed. The backdrop, names and numbers are the same examples.

**What is drawn**

- **Red around the whole screen**, in the HUD's danger red (`hud-danger`, #EF4B4B): a glow along all four edges, strongest in the corners, fading to nothing towards the middle. The middle of the screen stays clear, so the crosshair and what the player is aiming at are not covered.
- **Under the HUD:** the glow lies over the game view and under every HUD piece, so the crew list, stars, bars, toolbar and phone buttons stay readable.
- **How it shows (states strip):** full red at once when the bullet hits, then it fades away over about half a second. A new hit while it is fading goes back to full red. Several hits in a row keep it lit; it does not blink on and off.
- The health bar drops as it already does; the flash adds nothing else to the screen and no text.

**Sizes (for the UI Builder, once approved)**

- One oval fade over the whole screen, the same on computer and phone: its centre is the screen's centre and it reaches 0.6 of the screen's width and 0.6 of its height each way, so it stretches with the screen.
- Strength from the centre outwards, as a share of that reach: nothing up to 52%, 14% at 70%, 42% at 83% (the middle of each edge), 90% at 100% and beyond (the corners).
- It is a round fade, so it is one picture stretched over the whole screen: `Art/ui/source/version-3/hit-flash.png` (1280 x 720, red, see-through in the middle; exported from Figma after the approval). How it goes into the game is UI Builder's choice.
- The fade time (drawn as about 0.5 seconds) and the strength are examples. The real ones belong in a Config module.

**Checks**

- No HUD piece moved or changed against the approved frames; nothing new overlaps anything.
- The sheet's text is Nunito Bold and ExtraBold, smallest 12 px. The game frames have no new text.
- The HUD was looked at over the red along every edge and in the corners on both frames: the white text, the red health blocks and the yellow stars still read on the dark panels.

**Questions**

1. **Creator: is this flash right?** Recommendation: yes, as drawn: under the HUD, about half a second. **First answer, 2026-12-26: "It should be more than just the corner, have it around the screen as well"** ([[2026-12-26 173 Bullet-hit flash goes around the whole screen]]). Redrawn with red along every edge, strongest in the corners. **Approved by the creator, 2026-12-26: "the red flash is approved"** ([[2026-12-26 178 Bullet-hit flash approved]]).
2. **Ideas & Docs: does a baton hit flash too?** The creator's note names bullets. Recommendation: the same flash for any hit that takes health, so one signal always means "you were hurt".
3. **Coding and UI Builder: what tells the screen that a hit landed?** The flash needs a signal for each hit, or the screen can watch the player's health go down. **Answered by Coding, by message 2026-12-26:** the player attribute `BulletHitAt` (server time) changes each time a guard's bullet hits that player, also when that bullet knocks them down. A baton hit does not change it, so as Coding builds it the flash is for bullets only (question 2 stays open). Guards shoot about every 1.6 seconds each and several can shoot at once, so flashes can overlap; the drawing covers that (a new hit goes back to full red). `Health` (0 to 100, a bullet takes 20) is there too if the flash should be stronger at low health; not drawn, and not asked for. The signal is not in the game yet: it comes with Coding's playtest fixes.

## Earnings

The creator's rules: each bag that reaches the van pays every crew member $50, and nothing is kept if the heist is lost ([[version_3_plan]], [[2026-12-26 171 Version 3 prices, bazooka and glass approved]]). The money is Banana Bucks, written with a dollar sign ([[2026-12-26 172 The money is Banana Bucks]]). Drawn in [[2026-12-26 177 Earnings UI mocked up]]. **Waiting for the creator's approval; not sent to UI Builder.**

| Frame | Node | Picture |
|---|---|---|
| ver3 / Desktop / Win panel with earnings (1280 x 720) | `43:2` | ![[version-3-earnings-desktop-win-panel.png]] |
| ver3 / Phone / Win panel with earnings (844 x 390) | `44:2` | ![[version-3-earnings-phone-win-panel.png]] |
| ver3 / Desktop / Lobby: your Banana Bucks (1280 x 720) | `44:131` | ![[version-3-earnings-desktop-lobby.png]] |
| ver3 / Phone / Lobby: your Banana Bucks (844 x 390) | `44:263` | ![[version-3-earnings-phone-lobby.png]] |
| ver3 / Desktop / Heist lost: nothing earned (1280 x 720) | `44:417` | ![[version-3-earnings-desktop-heist-lost.png]] |

The numbers (3 bags, $150, $1,350) and the words are examples. The backdrops are `Maps/Getaway street 2026-12-26.jpg` and the lobby picture.

**What is drawn**

- **Win panel:** the themed panel the creator likes is kept (seal, ribbon, paper, ledger) and made wider. On the left are the three rows that are built: bags in the van, time and wanted level. On the right is a new box: "Each crew member earns", the amount large and in the bank's green, "3 bags x $50" under it, then a dashed line and "You now have" with the player's new total. No buttons, as built: the crew goes back to the lobby by itself.
- **One layout for computer and phone.** Five rows in one column do not fit a phone's height with readable text, so the pay sits beside the rows. The phone panel is the computer panel at 0.73.
- **Banana Bucks in the lobby:** a small dark chip top right, in the place the wanted stars take during the heist (the stars are hidden in the lobby, so the two never show together). It has a small banknote icon, a stand-in, and the amount. The shop opens from the gathering spot, so this is where the player sees what they can spend.
- **Heist lost:** the built knocked-down screen; its small panel reads "Heist lost. No Banana Bucks earned." Only the words are new. The crew list and the star in that frame are the old example and do not show everyone down.

**Sizes (for the UI Builder, once approved)**

- Computer: win panel 986 x 510, centred (at 147, 105). Card 866 x 406. Stats ledger 466 wide, earnings box 310 wide, 16 between them. Fredoka One: rows 21 px and 25 px as before; "Each crew member earns" 18 px, the amount 48 px, the sum line 17 px.
- Phone: the same panel at 0.73: 720 x 372 at 62, 9, inside the 47 px safe edges. The smallest text is the sum line at 12.4 px.
- Lobby chip, computer: 103 x 40, right edge at 1264, top at 16; Nunito ExtraBold 16 px, icon 20 px. Phone: 89 x 35, right edge at 797, top at 10; text 14 px, icon 17 px.
- The amount is `bank-green` (#2E8B57), a colour the panel already uses for its ribbon. Nothing else is new.

**Checks**

- The win panel's text is Fredoka One; the chip and the lost message are Nunito ExtraBold and Bold. The smallest text is 12.4 px (phone).
- The phone panel stays inside the safe edges (62 to 782 of 844) and clear of the top and bottom (9 px).
- On the lobby frames the chip overlaps nothing: it is right of the objective line and above the control hints or the phone's action button.

**Questions**

1. **Approved by the creator, 2026-12-26: "I approve all"** ([[2026-12-26 190 Earnings, shop and reload UI approved]]). The icons and item pictures stay stand-ins.
2. **Ideas & Docs: the words.** "Each crew member earns", "3 bags x $50", "You now have" and "Heist lost. No Banana Bucks earned." are my examples.
3. **Ideas & Docs: is the amount shown during the heist?** Drawn only in the lobby and on the win panel. Recommendation: keep it off the heist screen, which has the stars in that corner.
4. **Coding: what can the screen read?** It needs the bags delivered, the pay per bag and the player's saved total.
5. This answers question 4 in [[Base UI Plan]] (what the win panel lists) for version 3: bags, time, wanted level, the pay and the new total.

Not drawn: the amount counting up (motion), what the bags are worth on the van panel during the heist (the van panel itself is not drawn), and gamepad versions.

## The shop

Logged in [[2026-12-26 183 Shop UI mocked up]]. The shop is paid with Banana Bucks only ([[version_3_plan]]). It was drawn as opening from the crew's gathering spot; the creator has since approved a lobby before the heist, with the shop in its menu ([[2026-12-26 186 Lobby design approved]]). The panel does not change; the picture behind it and the way in do. Items and prices are the creator's ([[2026-12-26 174 Shop cosmetics list]], [[2026-12-26 171 Version 3 prices, bazooka and glass approved]], [[2026-12-26 175 No bandanas in the shop]]).

| Frame | Node | Picture |
|---|---|---|
| ver3 / Desktop / Shop (1280 x 720) | `45:2` | `UI/Mockups/version-3-shop-desktop.png` |
| ver3 / Phone / Shop (844 x 390) | `45:220` | `UI/Mockups/version-3-shop-phone.png` |
| ver3 / Shop: pieces and states | `46:2` | `UI/Mockups/version-3-shop-states.png` |

![[version-3-shop-desktop.png]]

![[version-3-shop-phone.png]]

![[version-3-shop-states.png]]

**What is drawn**

- **One dark panel over the lobby,** in the simple style (dark panel, Nunito, yellow for what is picked). The lobby behind it is dimmed. It is not the themed paper style: that stays for the win panel.
- **Top:** "Shop", the player's Banana Bucks (the same chip as in the lobby) and a close button.
- **Slots:** one tab per slot: Hat, Eyes, Face, Neck, Feet, Banana gun, Gear. The picked tab has the yellow edge. On a computer the tabs have an icon and a name; on a phone they are icons only, and the line under them names the slot.
- **Items:** one card per item in the picked slot, with its picture, name, and either its price, "Owned" or "Wearing". The picked card has the yellow edge.
- **Preview:** the player's monkey with the picked item on, the item's name, what the player will have left, and one large button.
- **The button** (states sheet): "Buy $300"; grey "Need $150 more" when the player has too little; "Wear" for a bought item; "Take off" for the one being worn.
- **Gear** holds the banana bazooka: $1,500, bought once. After that its card reads "Owned: 2 shots each heist" and there is no button.
- **Opening it:** not drawn. It will be a button in the lobby menu ([[2026-12-26 186 Lobby design approved]]). The row that showed a prompt at the gathering spot was taken off the states sheet ([[2026-12-26 188 Reload, bazooka and roll UI mocked up]]).
- The frames show the Hat slot: fedora (wearing), top hat (picked, $300), propeller cap ($300); the player has $1,350.

**Sizes (for the UI Builder, once approved)**

- Computer: panel 940 x 556, centred (at 170, 82), padding 22, corner 14. Title 26 px. Tabs 40 high, icon 20, text 14 px. Banana Bucks chip 106 x 38, close button 38 x 38. Cards 170 x 179 (picture 168 x 118), name 15 px, price 14 px, 12 between cards. Preview picture 300 x 236; button 300 x 48, text 18 px.
- Phone: panel 750 x 366 at 47, 12 (inside the 47 px safe edges), padding 12. Title 18 px. Tabs 46 x 40, icon only. Chip 96 x 40, close button 40 x 40. Cards 120 x 136 (picture 118 x 84), name 13 px, price 12 px. Preview picture 150 x 288 beside the cards; button 170 x 48, text 16 px.
- Colours are the simple HUD's variables: `hud-slot`, `hud-line`, `hud-text`, `hud-text-dim`, `hud-accent`, `hud-seg-empty`. Nothing new.

**Checks**

- All text is Nunito Bold or ExtraBold. The smallest is 13 px on the computer and 12 px on the phone.
- Nothing runs over the panel's edge on either frame (checked by script after the fix to the preview's height).
- Phone: the panel is 47 to 797 of 844, on the safe edges. The tabs (46 x 40) and the close button (40 x 40) are smaller than the buy button (48 high); if they are hard to hit in the game they need to grow.
- The monkey in the preview is a render of the game's monkey model (`Art/out/Monkey/preview/baked_threequarter.png`, cropped). The top hat on it and every item picture and icon are stand-ins drawn by hand.
- Nine of the stand-in pictures are exported for UI Builder as 48 px white SVG in `Art/ui/source/version-3/shop/` ([[2026-12-26 210 Creator's answers drawn into the loading screen and lobby]]): hat, top-hat, propeller-cap, eyes, face, neck, feet, gun, bazooka.

**Questions**

1. **Approved by the creator, 2026-12-26: "I approve all"** ([[2026-12-26 190 Earnings, shop and reload UI approved]]). The icons and item pictures stay stand-ins.
2. **Ideas & Docs: the seventh tab.** The bazooka is not a cosmetic, so it has its own tab, "Gear". The name is my example.
3. **Ideas & Docs: the words and the rules behind them.** "Wear", "Take off", "Owned", "Wearing", "Need $150 more", "You will have $1,050 left", "For looks only". Drawn as: a bought item is worn at once; one item per slot; an item can be taken off.
4. **How it opens** is settled: from the lobby menu ([[2026-12-26 186 Lobby design approved]]). To be drawn with the lobby.
5. **Ideas & Docs: buying.** Drawn as one press, no "are you sure". Recommendation: keep it that way; the item is shown on the monkey before the press.
6. **UI Builder: the preview.** In the game it should be the player's own monkey with the item on, not a picture.

Not drawn: the other six slots' pages (same layout, other cards), the banana gun skins on the gun, the shop on a gamepad, and any motion.

## Reload, the bazooka and the roll

Logged in [[2026-12-26 188 Reload, bazooka and roll UI mocked up]]. The rules as Coding built them ([[2026-12-26 184 Playtest fixes, reload, roll and earnings built]]): 6 shots in the gun and 6 spare, 2 seconds to reload, on R; an empty gun reloads by itself; the roll is crouch while sprinting and costs a quarter of the stamina. The keys and the numbers other than 6 shots and 2 magazines are Coding's choices, not the creator's. The bazooka has 2 shots each heist ([[2026-12-26 171 Version 3 prices, bazooka and glass approved]]).

| Frame | Node | Picture |
|---|---|---|
| ver3 / Desktop / Reload and bazooka (1280 x 720) | `49:2` | `UI/Mockups/version-3-reload-desktop.png` |
| ver3 / Desktop / Reloading (1280 x 720) | `49:156` | `UI/Mockups/version-3-reload-desktop-reloading.png` |
| ver3 / Phone / Reload and bazooka (844 x 390) | `49:310` | `UI/Mockups/version-3-reload-phone.png` |
| ver3 / Reload, bazooka and roll: pieces and states | `50:2` | `UI/Mockups/version-3-reload-states.png` |

![[version-3-reload-desktop-reloading.png]]

![[version-3-reload-phone.png]]

![[version-3-reload-states.png]]

**What is drawn**

These are the approved heist screens ([[Version 2 UI Mockups]]) with small additions. Nothing is moved.

- **Ammo:** the pill beside the toolbar reads "4 / 6": shots in the gun, large, then the spare shots, small and dim. The number in the gun's toolbar slot is the shots in the gun. The number is red when it is low and when the gun is empty, as already built in version 2; the creator confirmed it stays red from 2 down ([[2026-12-26 204 Lobby and loading screen details]]).
- **Reloading:** a yellow ring fills around the crosshair over the 2 seconds, and the pill reads "Reloading". A new line "R Reload" is in the control hints.
- **Bazooka:** a third toolbar slot with its shots left (2, 1, then dim at 0). While it is in hand the ammo pill shows the bazooka's shots.
- **Roll:** no new piece on the main screen. While sprinting, the crouch hint reads "Roll" instead of "Crouch"; it is dim when there is too little stamina. The stamina bar loses its chunk at once, and the segments just spent show as outlines for a moment.
- **Phone:** a round Reload button above Shoot; the badge on Shoot reads "4 / 6"; while reloading a ring fills around Shoot and around the crosshair too, because the thumb covers Shoot. While sprinting, the Crouch button shows a roll icon.

**Sizes (for the UI Builder, once approved)**

- Computer: toolbar with three 56 x 56 slots, 180 x 56, centred (at 550, 648). Ammo pill 10 to its right, 81 x 37: number 20 px, spare 14 px dim. "Reloading" pill 114 x 37, text 14 px. Ring 52 across, 4 thick, centred on the crosshair. Control hints 127 x 102 with four lines.
- Phone: toolbar 156 x 48 at 344, 332. Badge 38 x 16, right edge at 792. Reload button 52 x 52 at 740, 162, 8 above Shoot (moved 8 right in [[2026-12-26 200 Bullet-hit flash reviewed, reload icons exported]], so it clears the action button at 668, 168). Ring around Shoot 76 across, 4 thick.
- The ring is `hud-accent` yellow on a dark see-through ring, so it shows on light and dark floors.

**Checks**

- All new text is Nunito Bold or ExtraBold; the smallest is 12 px.
- Phone: the Reload button ends at 792 of 844, like the badge, inside the safe edge, and touches neither Shoot nor the guard's health tag.
- The toolbar stays centred with three slots on both screens.

**Questions**

1. **Approved by the creator, 2026-12-26: "I approve all"** ([[2026-12-26 190 Earnings, shop and reload UI approved]]). The icons and item pictures stay stand-ins.
2. **Ideas & Docs: the roll's cost on the stamina bar.** A quarter of the stamina is two and a half of the ten segments; the sheet shows three as an example. Either the bar is drawn smoother or the cost becomes a whole number of segments.
3. **Ideas & Docs and Coding: the bazooka's key and its reload.** Drawn as slot 3 with no reload (2 shots, then empty).
4. **Coding: what the screen can read.** Shots in the gun, spare shots, when a reload started and how long it is, the bazooka's shots, and whether there is stamina for a roll.
5. This answers the reloading part of question 13 in [[Base UI Plan]] for version 3 (a ring, 2 seconds). The crosshair's "on a target" and "blocked" states are still not drawn.

### The bazooka's crosshair

Logged in [[2026-12-26 209 Bazooka crosshair mocked up]]. The creator's rule ([[2026-12-26 203 Bazooka aim glow replaces wall cracks]]): while a player aims the bazooka at a breakable wall section or the counter, that section glows orange and the crosshair changes. Ideas & Docs asked for the drawing by message. **Approved by the creator ("Approve it", [[2026-12-26 215 Bazooka crosshair approved]]) and sent to UI Builder.**

| Frame | Node | Picture |
|---|---|---|
| ver3 / Desktop / Bazooka aim: on a breakable (1280 x 720) | `60:2` | `UI/Mockups/version-3-bazooka-aim-desktop.png` |
| ver3 / Phone / Bazooka aim: on a breakable (844 x 390) | `60:160` | `UI/Mockups/version-3-bazooka-aim-phone.png` |
| ver3 / Bazooka crosshair: states | `60:351` | `UI/Mockups/version-3-bazooka-crosshair-states.png` |

![[version-3-bazooka-crosshair-states.png]]

![[version-3-bazooka-aim-desktop.png]]

- **Normal:** a white ring with four short lines outside it and a dot in the middle. It is rounder and larger than the banana gun's cross, so the player sees which weapon is in hand.
- **On a breakable:** the same crosshair grows, the ring gets thicker and the four lines reach into the ring.
- **White in both states.** It was first drawn orange, and did not show: the wall behind it is glowing orange at that moment. The dark edge is stronger on a breakable for the same reason.
- The orange glow on the counter in the frames is a sketch of the game's own glow, not a UI piece. The frames zoom the lobby picture so the counter is under the crosshair.
- In the frames the bazooka is in hand: its slot is the picked one, the number reads 2, and the phone has no Reload button (the bazooka has no reload as drawn). On the phone, Shoot shows the bazooka and its shots, as UI Builder builds it ([[2026-12-26 210 Creator's answers drawn into the loading screen and lobby]]).
- Sizes: normal 48 across, ring 26 across and 2.4 thick, lines 6 long, dot 3.6. On a breakable 56 across, ring 30 across and 3.4 thick, lines 17 long, dot 5.2. The same on a phone. The banana gun's is 39 across.

**Questions**

1. **Creator: is the bazooka's crosshair right?** Recommendation: yes, white in both states. **Answered by the creator, 2026-12-26: "Approve it" ([[2026-12-26 215 Bazooka crosshair approved]]).** The two states are also in `Art/ui/source/version-3/` as SVG: `crosshair-bazooka.svg` (48) and `crosshair-bazooka-breakable.svg` (56).
2. **Coding: out of shots.** Not drawn; suggested: the normal crosshair, faded, as the gun's is while reloading.

Not drawn: gamepad versions, motion, and the bazooka's blast.

## The loading screen

**Approved by the creator ("Approve it", [[2026-12-26 202 Loading screen approved]]) and sent to UI Builder.** Drawn in [[2026-12-26 195 Loading screen mocked up]]. The creator added a loading screen to version 3 ([[2026-12-26 185 Loading screen, lobby and model icons added to version 3]]); Ideas & Docs asked for the mockup by message.

| Frame | Node | Picture |
|---|---|---|
| ver3 / Desktop / Loading screen (1280 x 720) | `53:2` | `UI/Mockups/version-3-loading-desktop.png` |
| ver3 / Phone / Loading screen (844 x 390) | `53:13` | `UI/Mockups/version-3-loading-phone.png` |
| ver3 / Loading screen: states | `53:24` | `UI/Mockups/version-3-loading-states.png` |

![[version-3-loading-desktop.png]]

![[version-3-loading-phone.png]]

**What is drawn**

- A full screen in the bank's colours: dark green with a lighter glow in the middle and a thin gold line near the edges. The title "BANANA HEIST" in banana yellow, the monkey, one line of words, a bar that fills, and a tip. **The tip was taken off in [[2026-12-26 210 Creator's answers drawn into the loading screen and lobby]]: the creator decided there is no tip line ([[2026-12-26 204 Lobby and loading screen details]]).** Nothing else moved.
- It uses Fredoka One and the bank's colours, like the win panel, not the dark style of the heist screens. This is UI Designer's choice: it is the game's front page, not something read during play.
- One screen for two moments (states sheet): joining the game ("Loading the bank...") and after the lobby's countdown ("Driving to the bank..."). **Coding's rule since then ([[2026-12-26 208 Lobby home redrawn to Coding's lobby rules]]): it shows after pressing Play, Private room or Join, not after the countdown.** When it shows is Coding's; the look does not change.
- The monkey is a render of the game's model (`Art/out/Monkey/preview/baked_threequarter.png`, cropped).

**Sizes (for the UI Builder, once approved)**

- Computer: title 88 px, centred, top at 72. Monkey 209 x 320 at 535, 196. Line 22 px at 546. Bar 520 x 22 at 380, 588, gold edge 2. Tip 18 px at 634. Gold line 3 thick, 24 in from the edges, corner 20.
- Phone: monkey 164 x 250 at 146, 78. Title 54 px at 350, 78. Line 16 px. Bar 380 x 18 at 362, 208. Tip 14 px at 250. Gold line 2 thick, 12 in.
- Colours are the "BananaHeist colours" variables: `bank-green-dark`, `banana`, `paper`, `paper-shade`, `gold`, `ink`.
- The monkey picture alone, see-through, 394 x 602: `Art/ui/source/version-3/loading-monkey.png` (cut from `Art/out/Monkey/preview/baked_threequarter.png`).

**Checks**

- All text is Fredoka One; the smallest is the phone's line of words at 16 px.
- Phone: everything is between 146 and 755 of 844, inside the safe edges.

**Questions**

1. **Creator: is the loading screen's look right?** Recommendation: yes. **Answered by the creator, 2026-12-26: "Approve it" ([[2026-12-26 202 Loading screen approved]]).** The look is approved; the words below are still examples.
2. **Ideas & Docs: the words.** The two lines and the tip are my examples. Whether tips belong here is open: the on-screen hints moved to version 4 ([[2026-12-26 181 Tutorial hints moved to version 4]]). **Answered by the creator through Ideas & Docs ([[2026-12-26 204 Lobby and loading screen details]]): no tip line.** The line of words is still an example.
3. **Coding and UI Builder: the bar.** Whether it can show real progress or only fills over a set time.

## The lobby

**Approved by the creator ("Approve it", [[2026-12-26 212 Lobby UI approved]]) and sent to UI Builder.** Drawn in [[2026-12-26 196 Lobby UI mocked up]], changed in [[2026-12-26 208 Lobby home redrawn to Coding's lobby rules]] and [[2026-12-26 210 Creator's answers drawn into the loading screen and lobby]]. The creator's lobby ([[2026-12-26 186 Lobby design approved]], [[2026-12-26 187 Crew stays together after a heist]], [[version_3_plan]]); Ideas & Docs asked for the mockup by message. It replaces the gathering spot behind the van.

| Frame | Node | Picture |
|---|---|---|
| ver3 / Desktop / Lobby home (1280 x 720) | `54:2` | `UI/Mockups/version-3-lobby-home-desktop.png` |
| ver3 / Phone / Lobby home (844 x 390) | `54:48` | `UI/Mockups/version-3-lobby-home-phone.png` |
| ver3 / Desktop / Lobby: join with a code | `54:94` | `UI/Mockups/version-3-lobby-join-desktop.png` |
| ver3 / Phone / Lobby: join with a code | `54:164` | `UI/Mockups/version-3-lobby-join-phone.png` |
| ver3 / Desktop / Lobby room (1280 x 720) | `55:2` | `UI/Mockups/version-3-lobby-room-desktop.png` |
| ver3 / Desktop / Lobby room: countdown | `55:89` | `UI/Mockups/version-3-lobby-room-countdown-desktop.png` |
| ver3 / Phone / Lobby room (844 x 390) | `55:179` | `UI/Mockups/version-3-lobby-room-phone.png` |
| ver3 / Lobby: pieces and states | `55:261` | `UI/Mockups/version-3-lobby-states.png` |

![[version-3-lobby-home-desktop.png]]

![[version-3-lobby-room-desktop.png]]

![[version-3-lobby-room-phone.png]]

![[version-3-lobby-states.png]]

**What is drawn**

- **Style:** the approved simple dark style, the same as the shop. The game's title is in Fredoka One and banana yellow, as on the loading screen.
- **Home:** the title, then the menu on the left: **Play** (large, yellow, "Join an open room or start your own"), **Private room** ("Get a code for your friends"), **Join with a code**, and under them **Shop**. Behind it is a view of the street; there is no monkey. The Banana Bucks chip keeps its place top right. (Redrawn in [[2026-12-26 208 Lobby home redrawn to Coding's lobby rules]] to Coding's rules: the first drawing had the player's monkey on the right and an Invite friends button here.)
- **Join with a code:** a small panel over the dimmed home: six boxes for the code and a Join button. On a phone it sits at the top, so the keyboard does not cover it. When it fails, a red line under the boxes (states sheet).
- **Room:** one panel. Top: "Your room", the code with a copy button, Invite friends. Left: the crew, four places, each with its colour dot, name, a crown for the room's creator, and "Ready" or "Not ready"; an empty place reads "Waiting for a player". Right: the bank, picked by the room's creator: Banana Savings Bank, and a locked "Coming soon" card. Bottom: Leave room and Shop on the left; how many are ready and the large **Ready up** button on the right.
- **The code's copy button, redrawn after approval ([[2026-12-26 222 Lobby code copy redrawn, build differences reviewed]]) and approved by the creator ("Approve it", [[2026-12-26 223 Lobby code copy approved]]):** a Roblox game cannot put text on the clipboard, so "Copied" could not be true. On a computer the button selects the code, the chip's edge and the small word turn yellow, and the word reads "Press Ctrl+C" for 4 seconds. On a phone or with a controller there is no copy button; Invite friends does that job. States sheet `55:261`, phone room `55:179`.
- **Built a little differently, reviewed and fine ([[2026-12-26 222 Lobby code copy redrawn, build differences reviewed]]):** while the game looks for a room the menu is dimmed and the pressed button's second line reads "Finding a room..." or "Making your room..." (Join reads "Joining..."); a red line under the menu if it fails; the join panel grows 24 px when its red line shows; the bank cards cannot be pressed while there is one bank; on a small phone (375 high) the crew rows are 33 high instead of 38.
- **Countdown:** when everyone is ready the bottom right reads "Heist starts in 5" with a Cancel button; then the heist starts. Cancel is the same as "not ready" (Coding).
- **Coding's rules that the drawing follows** (Coding's choices, passed on by Ideas & Docs, not yet the creator's; [[2026-12-26 208 Lobby home redrawn to Coding's lobby rules]]): the loading screen comes after Play, Private room or Join; Invite friends is only inside a room; Leave room shows only between heists; the first player in is the room's creator and it passes to the next when they leave, so the crown moves; the bank pick has no effect yet; a friend with the code can join during a heist. **The creator approved these rules ("Yes, both", [[2026-12-26 205 Duffle B2 and lobby rules approved]]).**
- **The shop's way in** is the Shop button, on the home and in the room. This replaces the prompt at the gathering spot.
- After a heist the crew comes back to this same room ([[2026-12-26 187 Crew stays together after a heist]]); nothing new is drawn for that.

**Sizes (for the UI Builder, once approved)**

- Home, computer: title 52 px at 72, 92. Menu 380 wide at 72, 172, gaps 10: Play 380 x 76 (26 px, second line 13 px), Private room and Join with a code 380 x 62 (18 px), Shop 380 x 52 (16 px). Chip 103 x 40 at 1161, 16.
- Home, phone: title 30 px at 47, 50. Menu 300 wide at 47, 96, gaps 8: Play 300 x 58 (20 px, second line 12 px), the next two 300 x 48 (15 px), Shop 300 x 44 (14 px). Chip 89 x 35 at 708, 10.
- Join with a code: computer 460 x 275 at 410, 210, boxes 60 x 68 (30 px), Join 52 high. Phone 380 x 212 at 232, 12, boxes 50 x 48 (24 px), Join 48 high.
- Room, computer: panel 1000 x 517 at 140, 116. Crew rows 66 high, names 18 px. Bank cards 200 wide. Small buttons 46 high (15 px). Ready up 260 x 56 (20 px). Countdown number 40 px.
- Room, phone: panel 750 x 328 at 47, 48. Crew rows 38 high, names 14 px. Bank cards 140 wide. Small buttons 44 high (13 px). Ready up 200 x 48 (17 px). The Banana Savings Bank card is as wide as its name needs: 202 on a computer, 155 on a phone; its picture fills it ([[2026-12-26 222 Lobby code copy redrawn, build differences reviewed]]).
- Nine of the stand-in icons are exported for UI Builder as 48 px white SVG in `Art/ui/source/version-3/lobby/` ([[2026-12-26 217 Lobby icons exported]]): play, lock, code, shop, copy, invite, crown, leave, bank.

**Checks**

- Text is Nunito Bold or ExtraBold except the title; the smallest is 12 px on the phone.
- Nothing runs over a panel's edge (checked by script on the three room frames).
- Phone: the room panel starts at 48, under Roblox's two top-left buttons, and ends at 376. The menu and the room stay inside the 47 px safe edges.
- **Found while drawing:** on a phone, a panel that starts higher than 48 at the left has its top-left corner under Roblox's two buttons. The approved shop panel starts at 12, so its title "Shop" would sit under them. To fix when it is built: start the phone shop panel lower or move its title right.

**Questions**

1. **Creator: is the lobby's look right?** Recommendation: yes: one menu on the home, one panel for the room. **Answered by the creator, 2026-12-26: "Approve it" ([[2026-12-26 212 Lobby UI approved]]).**
2. **Ideas & Docs: what Play does.** Drawn as one button that puts the player in an open room or starts one. If "solo" is its own choice, the home needs a fourth button. **Answered by the creator ([[2026-12-26 204 Lobby and loading screen details]], [[2026-12-26 205 Duffle B2 and lobby rules approved]]): one Play button; it joins the fullest open room or starts one, and readying up alone is how you play solo.** Play's second line now reads "Join an open room or start your own" (my words).
3. **Ideas & Docs: the words,** the bank's name ("The first bank" is a stand-in) and whether the room made by Play shows "Open room: anyone can join". **Answered by the creator ([[2026-12-26 204 Lobby and loading screen details]]): the bank is Banana Savings Bank; drawn in [[2026-12-26 210 Creator's answers drawn into the loading screen and lobby]].** **The creator also approved "Open room: anyone can join" for a room made by Play, where a private room shows its code ([[2026-12-26 214 Open room wording]]). It is already drawn so on the states sheet (`55:261`); no frame changed.**
4. **Ideas & Docs: Leave room** is their suggestion, drawn bottom left. **Cancel** during the countdown is mine, as the built lobby lets a player cancel. **Coding: Cancel is the same as "not ready"; Leave room shows only between heists.** **The creator: keep Cancel next to Leave room ([[2026-12-26 204 Lobby and loading screen details]]).**
5. **Coding: the code.** Six letters and digits is an example. Invite friends is expected to open Roblox's own invite window. **Coding: six letters and digits; Invite friends only inside a room, so it is off the home.**
6. **Ideas & Docs and Map Building: what is behind the menu.** Drawn over the street with the van. Whether the lobby is a place the monkey stands in or only a menu is not decided. **Coding: a view of the street, and no monkey in the menu; the home is redrawn so.** **The creator: the street with the van ([[2026-12-26 204 Lobby and loading screen details]]), as drawn.**
7. On a phone the room has no Banana Bucks chip (no space); the shop shows the amount.

Not drawn: gamepad versions, motion, the room as seen by someone who is not its creator (only the line above the bank cards changes), and the bank card's real picture.

## Review of the build

UI Builder put the screens in the game ([[2026-12-26 227 Version 3 screens in the game]]); UI Designer reviewed the 20 pictures in `UI/Built` against the frames ([[2026-12-26 229 Version 3 screens reviewed]]). They match. UI Builder's own changes are fine: phone shop cards 144 high with two-line names, the bank's card 167 wide on phones, the menu or room hidden while the shop is open, the shade over the street 0.6 see-through in the menu and 0.42 in the room. Four small fixes are asked for in the entry. The gold chain has its own stand-in icon, `Art/ui/source/version-3/shop/gold-chain.svg`.

## Still to draw

Nothing is waiting on UI Designer. Icons made from the 3D models were made by another session and approved by the creator for seven items ([[2026-12-26 199 Item icons from the models approved]]); the bazooka and the shop's cosmetics follow the same way, so UI Designer draws none and the stand-ins in these frames give way to them. Not drawn: gamepad versions, motion, and the shop's other six slot pages.
