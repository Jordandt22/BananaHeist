# Version 2 UI mockups

**Status (2026-12-26): the creator approved the look and the stand-in icons ("Yes, approve it", [[2026-12-26 116 Version 2 UI look and icons approved]]). **It is now built and in the game:** health, ammo, guard health, star messages and helping up ([[2026-12-26 128 Health, ammo and star messages on screen]]), then the drill panel ([[2026-12-26 132 Drill panel on screen]]); what was built and tested is in [[Base UI Built]]. The creator has also settled the game rules in the questions below ([[2026-12-26 123 Drill, ammo and guard health rules approved]]). The drill is built too ([[2026-12-26 129 Drill built]]): restarting is holding E for 3 seconds, Coding's number.** Ideas & Docs asked for it after the creator started version 2 ([[2026-12-26 110 Version 1 playtested, version 2 started]]). The contents come from [[version_2_plan]]. The style is the approved simple one ([[UI Style and Figma Mockups]]): dark see-through panels, Nunito, yellow accent, red only for danger. Logged in [[2026-12-26 112 Version 2 UI mocked up]]. The creator's first change, the same day: the health bar red and the stamina bar blue ([[2026-12-26 115 Health bar red, stamina bar blue]]). The frames and pictures show that.

Figma file: https://www.figma.com/design/kWSpiF1JQXYvJj9Z6MKKQk (same file and page as the look test).

## Frames

| Frame | Node | Picture |
|---|---|---|
| ver2 / Desktop / Health, ammo and stars (1280 x 720) | `23:3` | ![[version-2-desktop-health-ammo-stars.png]] |
| ver2 / Phone / Health, ammo and stars (844 x 390) | `23:6` | ![[version-2-phone-health-ammo-stars.png]] |
| ver2 / Desktop / Reviving a teammate (1280 x 720) | `23:4` | ![[version-2-desktop-reviving.png]] |
| ver2 / Desktop / Drill minigame (1280 x 720) | `23:5` | ![[version-2-desktop-drill.png]] |
| ver2 / Phone / Drill minigame (844 x 390) | `23:7` | ![[version-2-phone-drill.png]] |
| ver2 / Icons (approved as stand-ins) | `23:8` | ![[version-2-icons.png]] |
| ver2 / Pieces and states | `23:9` | ![[version-2-pieces-and-states.png]] |

The five lobby and start frames, drawn later and approved separately, are listed in "Lobby and start" below.

The pictures are in `UI/Mockups/`. The backdrops are crops of `Maps/Lobby in game 2026-12-25.jpg` and `Maps/Vault door shut 2026-12-25.jpg`. Names, numbers and messages in the frames are examples.

## What is drawn

Each line was my recommendation. The creator approved the look as drawn; the numbers and messages are still examples.

**Health and weapons**

- **Your health:** a row of ten red blocks with a heart, bottom left, above the stamina row (on a phone, just above the thumbstick, where the bars already are). Always on screen. Red is the creator's choice. At two blocks or fewer the panel gets a red edge and the heart turns red and beats, because the blocks are red already. At none it reads DOWN. The stamina row under it is blue, also the creator's choice. When it has run empty it goes pale blue and flashes until the player can sprint again (`MovementConfig.RecoverShare`, a quarter of the bar today), instead of turning red ([[2026-12-26 122 Empty stamina bar goes pale and flashes blue]]). The stamina and bag rows stay as built: shown only while they change.
- **Crew list:** a thin red health line under each name, empty with DOWN when that player is down. The bag and keycard marks stay.
- **Guard health:** a small tag of white blocks over a guard, shown only for a guard that has been hit and is near. The last block is red. A knocked-out guard's tag reads OUT. Five blocks is an example: Coding's `GunConfig` and `HealthConfig` now make it three hits, so the tag would have three blocks, one per hit. Coding, 2026-12-26: these are starting values and may change, so the pieces must work with other counts. The tag gets one block per hit needed, read from the Config; above about eight it becomes a plain bar. Your own ten blocks show a share of your health, whatever the number is, and the ammo is a plain number.
- **Banana ammo:** the number left sits on the gun's toolbar slot all the time. While the gun is out, a bigger number shows next to the toolbar on a computer, and as a yellow badge on the shoot button on a phone. The number turns red when low and at none. The 8 in the frames is an example; `GunConfig.Ammo` is 5 shots per player for the whole heist.
- **Getting a teammate up:** the helper sees the hold circle with the key and "Helping Koko up", with "Gets up with half health" under it. The player on the ground sees "Mango is helping you up" with the same circle. The knocked-down screen from version 1 stays as it is.

**Wanted stars 1 to 3**

- Three stars top right, as now (`StarConfig.MaxStars` is 3). When a star is added, a small line under the objective says what changed, then fades: "The guards are on alert", "Guards have drawn their guns", "More guards are arriving".

**Drill minigame**

- A panel just above the toolbar: the drill icon, "Drilling the vault door", the percentage, a row of twelve blocks for how far it has drilled, and a heat bar under it.
- The heat bar fills from the left. It has a yellow zone near the end and a red zone at the very end. While the heat is in the yellow zone the panel's edge turns yellow and it says "Cool it now". If the heat reaches the red zone the drill stops: the panel turns red, its title reads "Overheated", and the prompt is "Restart the drill" with the action key (the creator's rule, [[2026-12-26 123 Drill, ammo and guard health rules approved]]; restarting with the same key E is the creator's answer, [[2026-12-26 126 E restarts an overheated drill]]).
- On a computer the prompt shows a key (E in the frame). On a phone the action button, in its usual place above crouch, grows from 48 to 64 px, gets a yellow edge and a snowflake, with "Cool it!" above it. One tap cools the drill.
- Four states are on the states sheet: heating up, cool it now, overheated with the restart prompt, finished.

**Icons (approved as stand-ins)**

- One sheet, each icon at 48 px and at 24 px. Weapons and tools: banana gun, banana peel, drill, keycard, loot bag. Status: health, stamina, banana ammo, star, star off, drill heat, help up, down. Phone buttons: aim, shoot, jump, crouch, sprint, cool the drill.
- All hand-drawn stand-ins. The gun, peel and drill follow the approved model pictures in `Reference Images/map/`.
- The icon files are in `Art/ui/source/version-2/`: 18 SVG files at 48 px, exported from Figma after the approval. Shoot uses `banana-gun.svg`.

## Colours

The creator, 2026-12-26: "The health bar should be red and the stamina bar should be blue" ([[2026-12-26 115 Health bar red, stamina bar blue]]).

- `hud-health` is new in the Figma collection "Simple HUD colours": #EF4B4B, the same red as `hud-danger`. Used for health blocks and the crew list's health lines. It was first drawn green (#4ADE80).
- `hud-stamina` changed from near-white #E8EDF5 to blue #4DA6FF. That also turns the stamina row blue in the approved version 1 frames `14:16` and `14:17`; their pictures are replaced.
- The drill's progress blocks and heat fill stay white (`hud-text`).
- `hud-stamina-empty` is new: pale blue #B5D9FF, for the stamina blocks and the bolt after the bar has run empty ([[2026-12-26 122 Empty stamina bar goes pale and flashes blue]]).

## Sizes (for the UI Builder)

- Computer: health and stamina panel 172 x 54 at 16 px from the left and bottom; blocks 10 x 12 with 3 px gaps. Ammo number 20 px, 10 px right of the toolbar. Drill panel 400 px wide, 12 px above the toolbar. Star message 12 px text, 8 px under the objective.
- Phone (844 x 390, 47 px safe edges): health and stamina panel 142 x 47 at 47, 209; blocks 8 x 10. Drill panel 300 px wide, 8 px above the toolbar. Cool button 64 px at 660, 160 (same centre as the 48 px action button). Ammo badge on the shoot button's top right.
- Guard tag: blocks 10 x 6, 2 px gaps, with a small pointer under it.
- Heat bar: yellow zone from 62% to 86%, red from 86%. These are drawing numbers; the real ones belong in a Config module.

## Checks run on the frames

- All text is Nunito Bold or ExtraBold. The smallest text is 12 px.
- Nothing overlaps on any frame, and nothing but the guard's tag crosses the phone's safe edges.
- Phone buttons: aim 72, shoot 64, cool 64, jump 60, crouch 52, sprint 52 px. The smallest gap between two buttons is 10.1 px (aim and shoot, unchanged from the approved layout). With the gun out, the 64 px cool button is 26 px from shoot and 18 px from crouch.
- Icons were looked at on the sheet at 24 px. The drill and "down" are the least clear at that size.

## Questions

Game rules are not mine to decide. Each has a recommendation.

1. **Creator: is this look right for version 2?** Recommendation: yes, it adds to the approved style without changing it. **Answered 2026-12-26: "Yes, approve it"** ([[2026-12-26 116 Version 2 UI look and icons approved]]), after the bars were made red and blue.
2. **Creator: are the icons good enough to use?** Recommendation: approve them as stand-ins for now, as with the monkey buttons. **Answered 2026-12-26: approved with the look** ([[2026-12-26 116 Version 2 UI look and icons approved]]), and confirmed again the same day: "yes also for the icons as well" ([[2026-12-26 122 Empty stamina bar goes pale and flashes blue]]).
3. **Ideas & Docs: what happens when the drill overheats?** The frame only says "Overheated!". Recommendation: the drill stops and a player has to start it again, which costs time. **Answered by the creator, 2026-12-26 ([[2026-12-26 123 Drill, ammo and guard health rules approved]]):** the drill stops and has to be restarted. The overheated state now shows "Restart the drill".
4. **Ideas & Docs: does the drill run by itself once placed, or must a player stay with it?** The panel is drawn as showing while a player is at the drill. If it runs by itself, players away from it need a small warning that it is getting hot. **Answered by the creator, 2026-12-26 ([[2026-12-26 123 Drill, ammo and guard health rules approved]]):** a player has to stay with it, so the panel shows only at the drill, as drawn, and no far-away warning is needed.
5. **Ideas & Docs: is a tap before the yellow zone allowed?** Recommendation: it does nothing, so the button stays dim until the heat is in the zone. That keeps it easy on a phone. **Answered by the creator, 2026-12-26 ([[2026-12-26 123 Drill, ammo and guard health rules approved]]):** nothing happens, as drawn.
6. **Coding: which key cools the drill?** Drawn as E. **Answered by Coding, 2026-12-26:** E is right, it is already the action key for the other prompts; on a phone it is the action button, as drawn. The drill is the third part to be built, so its numbers come later.
7. **Ideas & Docs: is banana ammo one number, or a loaded amount plus spares? Can more be picked up?** Drawn as one number, which matches what Coding built: 5 shots per player per heist, no refills ([[2026-12-26 113 Health, baton and guard guns built]]). That is Coding's starting value, not a creator decision. **Answered by the creator, 2026-12-26 ([[2026-12-26 123 Drill, ammo and guard health rules approved]]):** one number, no pickups for now.
8. **Ideas & Docs: is a guard's health shown at all?** Recommendation: yes, but only after the guard is hit, so the screen stays clean while sneaking. **Answered by the creator, 2026-12-26 ([[2026-12-26 123 Drill, ammo and guard health rules approved]]):** shown only after a guard is hit, and only nearby, as drawn.
9. **Ideas & Docs: the three star messages.** Mine are examples. **Answered by the creator, 2026-12-26 ([[2026-12-26 123 Drill, ammo and guard health rules approved]]):** "Guards have drawn their guns" and "More guards are arriving", as drawn. The 1 star message is "The guards are on alert" ([[2026-12-26 124 One star message changed]]), because firing the banana gun gives 1 star with no chase; the states sheet is changed to match.
10. **Ideas & Docs: does health come back by itself?** Nothing is drawn for it. Coding built it with no healing ([[2026-12-26 113 Health, baton and guard guns built]]), a starting value. **Answered by the creator, 2026-12-26 ([[2026-12-26 123 Drill, ammo and guard health rules approved]]):** it does not come back by itself.
11. **Creator and UI Builder: what does the stamina bar do when it has run empty?** In the game it turns red, which now looks like health. Recommendation: it goes pale and flashes blue instead. **Answered by the creator, 2026-12-26: yes** ([[2026-12-26 122 Empty stamina bar goes pale and flashes blue]]). How fast it flashes is not decided; I suggest about twice a second.

## Lobby and start (drawn and approved 2026-12-26)

Ideas & Docs asked for this after the creator approved the rules ([[2026-12-26 144 Lobby and start approved]]): the crew gathers at a spot near the van, each player presses ready, and the heist starts after a short countdown. **The creator approved the look and the three stand-in icons ("Approve it", [[2026-12-26 149 Lobby and start look approved]]); It is built and in the game ([[2026-12-26 154 Lobby screen in the game]]), without the "Crew spot" label; the yellow ring is painted on the road ([[2026-12-26 152 Yellow ring at the gathering spot]]).** Drawn in [[2026-12-26 147 Lobby and start UI mocked up]].

| Frame | Node | Picture |
|---|---|---|
| ver2 / Desktop / Lobby: waiting for the crew (1280 x 720) | `35:2` | ![[version-2-lobby-desktop-waiting.png]] |
| ver2 / Desktop / Lobby: you are ready (1280 x 720) | `35:165` | ![[version-2-lobby-desktop-ready.png]] |
| ver2 / Desktop / Lobby: countdown (1280 x 720) | `35:333` | ![[version-2-lobby-desktop-countdown.png]] |
| ver2 / Phone / Lobby: waiting for the crew (844 x 390) | `36:2` | ![[version-2-lobby-phone-waiting.png]] |
| ver2 / Phone / Lobby: countdown (844 x 390) | `36:194` | ![[version-2-lobby-phone-countdown.png]] |

**What is drawn.** It reuses the approved pieces and adds five small ones. The words were examples; the creator has since approved them as drawn ([[2026-12-26 148 Lobby rules approved]]).

- **Objective line:** "Meet your crew at the van", then "Get ready" during the countdown.
- **Crew list:** each name gets a yellow tick when that player is ready, or "Not ready" in dim text. The red health lines stay.
- **Ready count:** a small pill under the objective line, "2 of 4 ready", then "Everyone is ready". It uses the place of the star message; the two never show together.
- **Ready prompt, computer:** above the toolbar, key E and "Ready up". Once pressed it reads "You are ready" with a dim key E and "Cancel".
- **Ready button, phone:** the action button grows to 64 px with a tick and the label "Ready", as it does for cooling the drill. Once pressed it shows a cross and "Cancel".
- **Countdown:** a panel in the upper middle, "Heist starts in" and a large number.
- **Crew spot:** a yellow ring on the road by the van with a small "Crew spot" label above it. It is in the world, not on the screen, so Coding or Map Building would make it; the drawing is only a suggestion. Map Building has placed the invisible spot on the road behind the van and asked the creator about a painted yellow ring ([[2026-12-26 146 Gathering spot marker placed]]); Coding plans that ready only counts while a player stands in the spot, which is recommendation 2 below.
- Health, stamina and the toolbar show as in the heist, so the screen does not change when the heist starts. The wanted stars and the crosshair are hidden.
- New icons, approved as stand-ins: a tick, a cross, and the small arrow on the crew spot label. Files in `Art/ui/source/version-2/`: `ready-tick`, `button-ready`, `button-cancel`, `spot-arrow`.
- The backdrop is `Maps/Getaway street 2026-12-26.jpg`, which has no monkeys in it.

**Sizes.** Computer (1280 x 720): ready count centred at y 59; ready prompt centred at y 592, 38 high, 18 above the toolbar; countdown panel centred at y 132, 154 x 114, number 72 px, label 14 px; tick 14 px and "Not ready" 12 px at the right end of each crew row. Phone (844 x 390): ready count centred at y 47; action button 64 px at (660, 160) with its label at y 131, as for the drill; countdown panel centred at y 84, 125 x 80, number 48 px.

**Checks.** All text Nunito Bold or ExtraBold, smallest 12 px. No piece overlaps another (only the thumbstick and its label, and the jump and sprint buttons' square boxes, as in the approved frames). Nothing outside the 16 px edge on computer or the 47 px edge on phone, apart from the crew spot in the world. One picture per frame, the backdrop.

**Questions.** The rules are not mine to decide. Each has a recommendation. **The creator answered questions 2 to 4 and 6 to 9 on 2026-12-26 ("Yes, they work", [[2026-12-26 148 Lobby rules approved]], written by Ideas & Docs): as recommended, with a 5 second countdown, and the wording as drawn. That did not approve the look, question 1.**

1. **Creator: is this look right, with the three stand-in icons?** Recommendation: yes. **Answered 2026-12-26: "Approve it"** ([[2026-12-26 149 Lobby and start look approved]]). The ring and label on the road are not part of it; they are Map Building's question to the creator.
2. **Ideas & Docs: does a player have to stand on the crew spot to press ready?** Recommendation: yes. The prompt shows only on the spot, and walking off makes the player not ready again. **Coding, by message 2026-12-26, its own choice for now:** built that way.
3. **Ideas & Docs: can a player take ready back, and does that stop the countdown?** Recommendation: yes to both, as drawn. **Coding, by message 2026-12-26, its own choice for now:** pressing again or leaving the spot takes ready back and stops the countdown.
4. **Ideas & Docs: how long is the countdown?** Drawn as 3, an example. Recommendation: 3 to 5 seconds, as a Config number. **Coding, by message 2026-12-26, its own choice for now:** 5 seconds.
5. **Coding: which key is ready?** Drawn as E, the action key, and the action button on a phone. **Coding, by message 2026-12-26, its own choice for now:** it first used R, then switched to E as drawn, with X on a controller (the action button). The screen reads `Ready` per player and `StartAt`, the server time the heist starts.
6. **Ideas & Docs: a player alone.** Recommendation: the countdown starts as soon as they press ready.
7. **Ideas & Docs: a player who joins during the countdown.** Recommendation: the countdown stops and the count shows one more player to wait for.
8. **Ideas & Docs: are health, stamina and the toolbar shown before the heist starts?** Drawn as shown, so there is less to build and nothing jumps at the start.
9. **Ideas & Docs: the words.** Mine are examples.

Not drawn: a gamepad version, and a player standing away from the spot (the same screen without the prompt).

**What the game gives the screen (Coding, by message 2026-12-26):** before a heist the workspace attribute `HeistState` is "Gathering". Each player is away from the spot, at the spot and not ready, or ready; the drawing shows "Not ready" for the first two. The game knows how many are ready and who, and runs the countdown once everyone is. Until this design is approved and built, Coding shows a plain text button at the top.

## Not drawn

- Vision cones: they are in the world, not on the HUD. **Built by Coding with the creator's colours ([[2026-12-26 139 Vision cones built, baton in use]])**, as one filled area on the floor; white has extra brightness so it shows on the pale lobby floor. Coding first described them (by message, 2026-12-26) as a stand-in: light on the floor in front of guards within 60 studs, cut off by walls, pale yellow when calm, orange as the "?" fills, red in a chase. Not drawn by me. **The creator chose the colours, 2026-12-26: "Use white, yellow, red"** ([[2026-12-26 134 Vision cones are white, yellow and red]]), which was my recommendation: use the HUD's colours, so white and faint when calm, banana yellow (`hud-accent`) while a guard is noticing you, as the suspicion arc is, and red (`hud-danger`) in a chase. Orange is not in the style. The colours are in `shared/Config/VisionConeConfig` (`CalmColor`, `NoticingColor`, `ChaseColor`, and how see-through each is), so Coding changes them in one file. How strong each one is, is Coding's to tune.
- A warning for the baton wind-up, and anything on screen when a guard's shot hits you. The guards' weapons are realistic now ([[2026-12-26 111 Guard weapons are realistic]]); they have no icons, because the sheet is for the players' things.
- Civilians.
- The lobby and start screen was not drawn in the first round; it is drawn now, see "Lobby and start" above.
- Gamepad versions.
- The pieces version 1 still lacks ([[Base UI Plan]]).
