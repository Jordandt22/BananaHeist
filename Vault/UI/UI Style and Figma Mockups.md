# UI style and Figma mockups

**Status (2026-12-25): the creator approved the simple look (third pass) for the in-heist and knocked-down screens.** The creator's words to UI Designer on seeing the pictures: "Approve it"; logged by Ideas & Docs in [[2026-12-25 64 Simple UI style approved]]. The approval covers the look; the stand-in icons and the pieces not drawn yet are not approved. The creator asked for this pass through Ideas & Docs: "I think keeping it simplifying it and not forcing the theme could be nice, look at deadseam's UI if you can". It covers the in-heist screen on phone and desktop and the knocked-down screen, with the contents from [[Version 1 UI]]. The win panel is left as it is.

Before that: the creator's verdict on the second pass, relayed by Ideas & Docs ([[2026-12-25 39 UI feedback, win panel liked]]): "i like the complete menu but the other stuff needs reworking but its fine for now, no more changes". So the **win panel is liked**, and the **in-heist screens are to be reworked later**; they stay as drawn for now. Before that, the creator liked the idea of the first pass but found it "a little too simple" and asked for textures. The theme is the creator's choice and is recorded in [[Art and Audio Direction]]; this note holds how it is drawn.

## Figma file

- Name: **BananaHeist UI**, in jordandt22's Team.
- Link: https://www.figma.com/design/kWSpiF1JQXYvJj9Z6MKKQk
- Key: `kWSpiF1JQXYvJj9Z6MKKQk`
- Page: "Look test - cartoon bank". The v1 frames sit at the top, the v2 frames below them, the v3 simple frames at the bottom.

## Frames

| Frame | Node | Picture |
|---|---|---|
| v3 simple / Phone / In heist (844 x 390) | `14:16` | ![[look-test-03-phone-in-heist.png]] |
| v3 simple / Desktop / In heist (1280 x 720) | `14:17` | ![[look-test-03-desktop-in-heist.png]] |
| v3 simple / Desktop / Knocked down (1280 x 720) | `14:18` | ![[look-test-03-desktop-knocked-down.png]] |
| v2 / Phone / In heist (844 x 390) | `10:2` | ![[look-test-02-phone-in-heist.png]] |
| v2 / Desktop / In heist (1280 x 720) | `10:83` | ![[look-test-02-desktop-in-heist.png]] |
| v2 / Desktop / Win panel (1280 x 720) | `11:2` | ![[look-test-02-win-panel.png]] |
| v1 / Phone / In heist | `3:2` | ![[look-test-01-phone-in-heist.png]] |
| v1 / Desktop / In heist | `3:60` | ![[look-test-01-desktop-in-heist.png]] |
| v1 / Desktop / Win panel | `4:2` | ![[look-test-01-win-panel.png]] |

The pictures are in `UI/Mockups/`. v1 is kept only for comparison.

Version 2's frames (health, ammo, stars, revive, the drill minigame and an icon sheet) are in [[Version 2 UI Mockups]]. The creator approved their look and the stand-in icons on 2026-12-26 ([[2026-12-26 116 Version 2 UI look and icons approved]]).

## The look, third pass: simple (approved by the creator, 2026-12-25)

Modelled on DeadSeam's HUD, without its corner brackets and without any bank dressing.

- **Panels:** dark and see-through (#10141C at 80%), a thin light edge, softly rounded (10 px), no textures, no shadows, no outlines.
- **Text:** Nunito for everything, Bold and ExtraBold, white on the dark panels. Dimmed grey for second lines and for a teammate who is down. Text that sits straight on the game view (the "?" and "YOU'RE DOWN") has a soft dark shadow.
- **Accent:** banana yellow only: the selected item's edge, lit stars, the bag-fill blocks, the hold circle, the suspicion arc, the bar at the left of the objective line.
- **Red:** only for danger: the word DOWN and the knocked-down screen. Since 2026-12-26 red is also the health bar's colour, at the creator's request ([[2026-12-26 115 Health bar red, stamina bar blue]]).
- **Bars:** ten small blocks. Bag fill is yellow, stamina is blue (white until 2026-12-26, when the creator asked for blue: [[2026-12-26 115 Health bar red, stamina bar blue]]). Both sit in one small panel at the bottom left: in the corner on the computer, and on a phone at the left edge just above the thumbstick (8 px gap). The creator asked for this after approving the look, relayed by Ideas & Docs: "I think for the UI the bag and stgamina should be bottom left" ([[2026-12-25 68 Bag and stamina move to bottom left]]); the frames and pictures were updated the same day.
- **Crew status:** one row per player: bandana colour dot, name, then what they have on the right (bag, keycard) or DOWN in red.
- **Toolbar:** dark square slots; the selected one has a yellow edge. Slot numbers only on the computer.
- **Action prompt:** a hold circle that fills in yellow. On the computer it holds the key and sits beside the label; on a phone it is a 64 px round button near the right thumb with the label above it.
- **Control hints (computer only):** key caps with Crouch, Sprint and Shift lock on the right edge.
- **Phone buttons (creator, 2026-12-25; [[2026-12-25 72 Phone buttons, aim where jump was, own jump button, monkey icons]], [[2026-12-25 73 Separate aim button and crosshair]], [[2026-12-25 74 Phone shoot button drawn, monkey on the jump button]]):** six round dark buttons of our own under the right thumb, in place of the hints and of Roblox's jump button. **Aim** (72 px, yellow edge, a crosshair) sits bottom right where Roblox's jump button was; it is a tap switch: tap to raise the gun, tap again to lower it (creator, [[2026-12-25 79 Aim is a tap switch on phones]]). **Shoot** (64 px, the banana gun) sits straight above aim. **Jump** (60 px, a jumping monkey) sits left of aim. **Crouch** (52 px, a crouching monkey) sits up and to the left of aim, **sprint** (52 px, a running monkey) left of that. The **action** button (64 px, hold circle) is its own button above crouch, with its label above it; it never turns into shoot. In the 844 x 390 frame: aim at 719, 296; shoot at 726, 222; jump at 647, 308; crouch at 662, 242; sprint at 600, 266; action at 668, 168. Gaps between buttons are 10 px or more. The creator approved the aim, jump, crouch and sprint buttons and the monkey icons ("Yes but make the jump button also have the monley"); they then approved the shoot button above aim and the action button's place too ("Yes, keep them", [[2026-12-25 75 Phone button layout approved]]). The whole six-button layout is approved; the icons are still stand-ins.
- **Two details the frames do not show, chosen by the UI Builder while building (2026-12-25) and fine by UI Designer:** if two actions are possible at once, the second action button goes to the left of the first; crouch and sprint get a yellow edge while they are on. Neither has been shown to the creator.
- **Suspicion:** a short yellow arc around the screen centre with an arrowhead pointing at whoever is noticing you, and a "?" beside it. The arc fills as they notice.
- **Teammate marker:** a small dark tag with a pointer, floating over the teammate in the world.
- **Knocked down:** the view is tinted dark red, "YOU'RE DOWN" in the middle, a short red rule, and a small panel saying who is helping with a block bar.
- **Sizes:** smallest text 12 px. Phone: crew panel 150 x 98, objective 13 px, tap targets 48 (item slots), 52 (crouch, sprint), 60 (jump), 64 (shoot, action) and 72 (aim). The crosshair is 39 px on both phone and computer. The computer uses the same pieces at 1.15.
- **Phone layout:** as before: 47 px clear at the left and right edges, the top-left left for Roblox's buttons, and Roblox's thumbstick drawn as a dashed ghost. Roblox's jump button is no longer shown: ours replaces it.

Building it in Roblox would need no images for the panels: plain frames with a corner radius, an edge line and a see-through colour. Only the icons are images.

## The look, second pass (win panel liked; in-heist pieces to be reworked later)

- **Paper plates (panels):** cream paper with a light grain and a soft top-to-bottom shade; a dark outline; inside it a gold trim band and a fine dark line; rounded corners; a hard dark shadow below with no blur.
- **Buttons:** glossy. A top-to-bottom colour shade, a white shine on the upper half, a darker lip along the bottom edge, the dark outline and the hard shadow. Main buttons are banana yellow, second buttons are cream.
- **Item buttons:** a brass bezel around a glossy face. The selected item has a brighter bezel, a yellow face and sits 4 px higher. Count badges are green, key badges are small cream key caps.
- **Wanted stars:** each star sits in a round sunken socket; lit stars are two-tone gold with a glint, unlit stars are dull.
- **Carrying chip:** the bag sits in a round brass medallion.
- **Desktop item tray:** a wooden plank with grain lines and a brass rivet at each end.
- **Win panel:** a green ribbon banner with folded tails, a gold seal with a banana on top, brass rivets in the corners, the numbers in a sunken ledger box over a faint banknote rosette, a fine wavy engraved band along the bottom, and a banana bunch and coins at the bottom corners.
- **Text:** Fredoka One for everything, with a 1 to 2 px light edge under dark text and a dark edge under white text. Text always sits on calm paper or a plain button face.
- **Colour use:** red only on the WANTED tag. Green on the win ribbon and count badges. Gold on trim, stars, seal and coins.
- **Sizes:** smallest text 12 px (phone captions); labels 18 to 22; numbers 25 to 26; the win title 40. Phone tap targets: item buttons 68 px, the action button 58 px tall. The phone frame uses the pieces at scale 1, desktop at 1.3.
- **Phone layout:** 47 px kept clear at the left and right edges for the notch; the top-left is left for Roblox's own buttons; the thumbstick and jump button are drawn as dashed ghosts so nothing of ours sits on them.

## Building the second pass in Roblox (for the UI Builder, once approved)

- Plates, buttons, bezels and the wooden tray are meant as 9-slice images: the outline, trim, lip and rivets live in the corners and edges and the middle stretches.
- The paper grain is meant as one small tileable image laid over the plate.
- The ribbon, seal, coins, banana bunch and icons are single images.
- Nothing is exported yet. That happens after approval.

## Colours

Flat colours are Figma variables in the collection "BananaHeist colours":

| Token | Hex | Used for |
|---|---|---|
| ink | #2B1D14 | Outlines, text, hard shadows |
| paper | #FFF4D6 | v1 panels |
| paper-shade | #EFDCA8 | v1 lip on cream |
| banana | #FFD23F | Banana icons, v1 buttons |
| banana-shade | #E3A712 | Icon shading, v1 lip |
| bank-green | #2E8B57 | v1 banner and badges |
| bank-green-dark | #1E6640 | Ribbon tails |
| gold | #F2B632 | Vault hub, v1 stars |
| gold-dark | #B97A12 | Engraved lines, dashed dividers |
| danger | #E5484D | v1 WANTED tag |
| danger-dark | #A82C31 | Not used yet |
| white | #FFFFFF | Text on green and red |
| slot-empty | #CDB98A | v1 empty star |
| wood, sack | #9A6A3A, #E2B777 | Icon parts |
| scene-wall, scene-floor, scene-marble | #6F8FA3, #C9D3D9, #F1EEE6 | Placeholder game view only |

The second pass adds shaded colours that are typed into the frames and are **not variables yet** (make them variables once the look is approved):

| Piece | Top to bottom | Lip or edge |
|---|---|---|
| Paper plate | #FFFAEA to #F5E0A6 | #D2B165; grain #8A6A2E at 32% |
| Gold trim | #FFE596 to #D99A1E | inner line #8A5A12 |
| Yellow button | #FFE777 to #FFC31F | #D9930B |
| Cream button | #FFFAEA to #F3DDA0 | #CDAA5C |
| Green (ribbon, badge) | #45B37A to #27804F | #17583A |
| Red (WANTED tag) | #F4777B to #D53A40 | #9E262B |
| Brass bezel, selected | #FFEFB0 to #D99A1E | #A8700C |
| Brass bezel, not selected | #EBD7A6 to #B4925A | #8E7040 |
| Wood tray | #C28D58 to #8E5C30 | #5F3C1B; grain #6E4722 |
| Lit star | #EFA41A outer, #FFD95A inner | |

The third pass has its own Figma variables, in the collection "Simple HUD colours":

| Token | Value | Used for |
|---|---|---|
| hud-panel | #10141C at 80% | Panels, round buttons |
| hud-slot | #0B0E14 at 74% | Toolbar slots |
| hud-line | #FFFFFF at 12% | Panel and slot edges |
| hud-text | #FFFFFF | Text |
| hud-text-dim | #B8C0CC | Second lines, a downed teammate's name |
| hud-accent | #FFD23F | Selected slot, lit stars, bag fill, hold circle, suspicion, and a guard's vision cone while noticing you (white when calm, hud-danger red in a chase; the creator, 2026-12-26) |
| hud-danger | #EF4B4B | DOWN, the knocked-down rule |
| hud-seg-empty | #FFFFFF at 16% | Empty bar blocks, key caps |
| hud-stamina | #4DA6FF | Stamina blocks. Blue at the creator's request, 2026-12-26; was #E8EDF5 |
| hud-health | #EF4B4B | Health blocks and the crew list's health lines. Red at the creator's request, 2026-12-26; first drawn green |
| hud-stamina-empty | #B5D9FF | Stamina blocks and bolt after the bar has run empty; they flash. The creator's answer, 2026-12-26 |
| bandana-blue, -red, -green, -purple | #3B82F6, #EF4444, #22C55E, #A855F7 | Crew dots; stand-ins until the real bandana colours are given |

## Not in the look test

- The icons are quick stand-in drawings, not an icon sheet.
- The game view behind the UI is a placeholder.
- The numbers shown (3 peels, 3 bags, 4:32, two stars) are examples, not rules.
- Motion ("things pop and bounce") is not shown: the frames are still pictures.
- No gamepad layout yet.
- The pieces are drawn by script and are not Figma components yet.

For the third pass:

- The game view is our real lobby (`Maps/Lobby in game 2026-12-25.jpg`, cropped), so the fill-bag prompt is shown in the lobby, not the vault.
- The picture shows every piece at once so the look can be judged. In play the bag bar shows only while filling and the stamina bar only while it changes ([[Version 1 UI]]).
- Names, the objective wording, bar amounts, one star and who is helping are examples. Keys are the built ones: C, Shift, Alt ([[2026-12-25 60 Sprinting, crouching and shift lock on Alt]]); E for the action is my example.
- Not drawn yet: the van panel, the "?" and "!" above heads, the lose screen, the stamina bar's red run-empty state, gamepad.
- The icons are still quick stand-ins, the three monkeys included: drawn by hand as white shapes, not from the character model.

## Figma tool notes

- A paint bound to a colour variable ignores the paint's own opacity. Use an unbound paint for see-through fills (scrims, ghosts).
- An inner shadow on a frame that does not clip its content is drawn outside the frame. Put the lip on a clipped "Face" frame and put badges on an outer wrapper.
- An inside stroke covers the edge of an inner shadow. Offset the inner shadow by the stroke width plus the part that should show.
- The grain is the NOISE effect: `{ type: 'NOISE', noiseType: 'MONOTONE', color, noiseSize, density, visible }`. It rejects a `blendMode` key. The TEXTURE effect roughens the edge of the shape instead, so it is not used.
- `createNodeFromSvg` keeps `rotate(...)` transforms, so rosettes can be drawn as rotated ellipses.
- A picture goes in with the `upload_assets` tool: ask for one upload address per target frame (`nodeIds`), then send the file's bytes to each with `curl --data-binary` and the right `Content-Type`. `createImageAsync` does not work in scripts.
- A script screenshot is dropped when it is too big: the phone frame fails at 2x and works at 1.5x.
- A decoration that must sit under the content of an auto-layout frame: `insertChild(0, node)`, then `layoutPositioning = 'ABSOLUTE'`, then size and place it.
