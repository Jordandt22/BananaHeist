# Base UI plan

The screens version 1 needs ([[version_1_plan]]) and the open questions. What the look is, and the Figma link, are in [[UI Style and Figma Mockups]].

Version 2's screens (health, ammo, stars, revive, the drill minigame) are in [[Version 2 UI Mockups]]. Look approved by the creator, 2026-12-26; built ([[2026-12-26 128 Health, ammo and star messages on screen]], [[2026-12-26 132 Drill panel on screen]]).

Version 3's screens are in [[Version 3 UI Mockups]]: the red flash around the screen on a bullet hit is approved by the creator ([[2026-12-26 178 Bullet-hit flash approved]]) and sent to UI Builder; earnings, the shop, and reload with the bazooka and the roll are approved by the creator ([[2026-12-26 190 Earnings, shop and reload UI approved]]) and sent to UI Builder; the loading screen is approved by the creator ([[2026-12-26 202 Loading screen approved]]) and sent to UI Builder; the lobby is approved by the creator ([[2026-12-26 212 Lobby UI approved]]) and sent to UI Builder.

**Built and in the game since 2026-12-25:** see [[Base UI Built]]. The table below is about the drawings.

## Screens

| Screen | Status (2026-12-25) |
|---|---|
| In-heist screen: crew status, objective line, wanted stars, toolbar, bag fill, stamina, suspicion, crosshair, action prompt, control hints or phone buttons, teammate marker ([[Version 1 UI]]) | Third pass, simple style, drawn for phone and desktop; **look approved by the creator** |
| Win panel | Look test, second pass, drawn for desktop; liked by the creator |
| Lose panel | Not started |
| Spotting marks: the "?" meter and "!" above heads | Not started; the game has stand-ins |
| Knocked down, and being helped up | Third pass, simple style, drawn for desktop; **look approved by the creator** |
| Objective line | Drawn in the third pass |
| Van panel: bananas delivered, who is aboard, leave countdown | Not drawn. Place approved by the creator: under the wanted stars, only while a player is near or in the van ([[Version 1 UI]]) |
| Filling a bag (hold to fill) | Drawn in the third pass as the action prompt with a hold circle |
| Lobby and start | Drawn 2026-12-26 for computer and phone ([[Version 2 UI Mockups]], section "Lobby and start"; [[2026-12-26 147 Lobby and start UI mocked up]]); **look approved by the creator** ([[2026-12-26 149 Lobby and start look approved]]); built ([[2026-12-26 154 Lobby screen in the game]]) |
| Gamepad versions | Not started |

**Built (2026-12-25):** the UI Builder has put the approved UI in the game ([[2026-12-25 85 Base UI switched on]]); what is built and its pictures are in [[Base UI Built]]. Where it differs from the frames is listed in that entry.

**Drawings the UI Builder is missing** (stand-ins or left out in the game; none asked for by the creator yet): the van panel, the lose screen, a "Help up" icon, a second action button on phones, the crosshair's other states (question 13), final icons.

## Open questions

Each has a recommendation. Answers are recorded here when the creator gives them.

1. **Creator: does the cartoon bank look go further as drawn?** Recommendation: yes, with a real icon sheet as the next step.
   - First pass, 2026-12-25: not approved as drawn. The creator, relayed by Ideas & Docs: "I like the concept but its a little too simple, can you improve the design and make add some textures or something".
   - Second pass, 2026-12-25: the win panel is liked; the in-heist screens need reworking later. The creator, relayed by Ideas & Docs ([[2026-12-25 39 UI feedback, win panel liked]]): "i like the complete menu but the other stuff needs reworking but its fine for now, no more changes". UI work is on hold until the creator asks.
   - Third pass, 2026-12-25: the creator asked for a simpler style, relayed by Ideas & Docs: "I think keeping it simplifying it and not forcing the theme could be nice, look at deadseam's UI if you can". Drawn as dark see-through panels over our lobby. **Approved by the creator, 2026-12-25 ("Approve it"), for the in-heist and knocked-down screens** ([[2026-12-25 64 Simple UI style approved]]). Recommendation: go with the simple style for everything in play, and keep the win panel the creator likes as the one themed screen.
2. **Creator: are the wanted stars on screen before anyone is spotted?** Recommendation: hidden until the first star, then they pop in.
3. **Creator: on a phone, is the action button fixed near the right thumb?** Recommendation: yes, as drawn; a prompt on the object itself is hard to reach.
4. **Ideas & Docs: what does the win panel list?** Bags in the van and the wanted level exist in the game; the time is my example. Rewards are not decided ([[Game Overview]]). **Version 3 (2026-12-26):** the creator's earnings rule adds the pay and the player's new total; drawn in [[Version 3 UI Mockups]], waiting for the creator's approval.
5. **Ideas & Docs: does a player have a counted number of banana peels?** The "3" badge is an example.
6. **Coding: which key opens a door or the vault?** Help up is F and picking up a bag is E ([[2026-12-25 32 Banana bags and the getaway van]]). The mockup shows E for "Open"; opening is not built.
7. **Ideas & Docs: what does a knocked-down player see?** The silly injuries are not designed ([[Stealth and Detection]]). Partly answered by [[Version 1 UI]]: "You're down" and whether someone is helping, which is what the third pass draws. Still open: whether the view is tinted, and whether help has a progress bar (mine is an example).
8. **Ideas & Docs: where does the van panel go, and when does it show?** [[Version 1 UI]] gives it no place. Recommendation: top right under the wanted stars, only while a player is near or in the van. **Answered 2026-12-25: the creator approved exactly that** ([[2026-12-25 64 Simple UI style approved]], [[Version 1 UI]]).
9. **Creator: on a phone, do crouch and sprint sit beside the jump button as drawn?** Recommendation: yes; they are held or tapped while moving, so they belong under the right thumb. **Answered 2026-12-25 ([[2026-12-25 72 Phone buttons, aim where jump was, own jump button, monkey icons]]):** the creator wants an aim button where the jump button was, our own jump button, and monkey icons for crouch and sprint. Redrawn that way; the bars just above the thumbstick are confirmed ("Yes keep it").
10. **Ideas & Docs and Coding: what does the phone's aim button do, and how does a phone player shoot?** Not decided. Recommendation: hold aim to raise the gun and show the crosshair, let go to lower it; while aiming, the action button becomes the shoot button, so no sixth button is needed. **Answered 2026-12-25 ([[2026-12-25 73 Separate aim button and crosshair]], relayed by Ideas & Docs):** no. The creator: "No there should be a separate aim button, also there should be a crosshair as well". Read by Ideas & Docs as aim, shoot and the action button being three separate buttons; drawn that way.
11. **Coding: hide Roblox's own jump button on phones and make ours jump.** The LihFolk notes say games use their own buttons bound to actions and hide the default touch controls ("Mobile Button Layout Editor", "Vehicle Controls on Phone and Gamepad"); how to hide only the jump button is for Coding to confirm. **Coding, 2026-12-25: still open.** Making our button jump is simple. Hiding only Roblox's button is not confirmed: Coding names it as `TouchGui.TouchControlFrame.JumpButton` in `PlayerGui` and says Roblox's own scripts may show it again; Coding will test it when building the phone buttons.
12. **Creator and Coding: on a phone, is aim a switch (tap on, tap off) or a hold?** Aim and shoot are both under the right thumb, so one thumb cannot hold aim and tap shoot. Recommendation: tap aim to raise the gun and show the crosshair, tap again to lower it. **Coding, 2026-12-25: agrees**; it matches the built gun, where key 1 takes it out and puts it away and the crosshair and over-the-shoulder camera stay on while it is out ([[2026-12-25 76 Banana gun built, guard feet fixed]]). **Answered by the creator, 2026-12-25: "Yes, tap switch"** ([[2026-12-25 79 Aim is a tap switch on phones]]).
13. **UI Designer: draw the crosshair's states.** Coding's stand-in `client/GunCrosshair` has four: normal, yellow on a target, shot blocked by something, and reloading (1 second). The mockup shows only the normal one. Not asked for by the creator yet. Version 3: the reloading state is drawn as a ring that fills over 2 seconds ([[Version 3 UI Mockups]], [[2026-12-26 188 Reload, bazooka and roll UI mocked up]]); approved in [[2026-12-26 190 Earnings, shop and reload UI approved]]. The bazooka's crosshair, normal and on a breakable wall, is approved by the creator ([[2026-12-26 215 Bazooka crosshair approved]]) and sent to UI Builder.
14. **UI Builder: is the toolbar left out on purpose?** The approved frames and [[Version 1 UI]] have a toolbar bottom centre (banana gun, later the peel). The built pictures show none, and entry 85 does not list it as a difference. Asked 2026-12-25. **UI Builder, 2026-12-25: no, it was missed.** In the game since [[2026-12-25 92 Toolbar added]].
15. **Creator and UI Builder: the stamina bar is blue now, so what does it do when it has run empty?** The creator, 2026-12-26: "The health bar should be red and the stamina bar should be blue" ([[2026-12-26 115 Health bar red, stamina bar blue]]). The built bar is white and turns red when run empty ([[Base UI Built]]); red now reads as health. Recommendation: blue, going pale and flashing when run empty. **Answered by the creator, 2026-12-26: yes** ([[2026-12-26 122 Empty stamina bar goes pale and flashes blue]]). Drawn on the version 2 states sheet and built.
