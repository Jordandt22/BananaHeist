# Keycard reader and gold keycard, proposal 2

[Four-view sheet](keycard-v2.png) for creator review. The [first version](keycard-v1.png) had a card that was too tall and thick for the slot.

## Visual direction

The [[map-prompts]] brief calls for a wall-mounted reader with one large red light, a slot and an oversized gold keycard. The [bank lobby](../../Reference%20Images/map/scene_lobby.png) supplies the emerald and gold accents. The [vault door](../../../Art/out/VaultDoor/preview/baked_threequarter.png) supplies the blue-grey metal finish. The proposed keycard has a pale gold chip on its front and a dark stripe on the reverse. LihFolk's *Low-Poly and Stylized Modeling* guided the single prominent red lens and broad rounded silhouette.

## For modeling

- Use the front view for the card proportions. The rear card is drawn slightly larger. Give the same card a chip on one face and a stripe on the other.
- The drawing leaves clearance for the short edge to enter first. On this sheet the slot measures about 171 by 43 pixels through its centre, and the edge of the card measures about 155 by 29. Check clearance with the final geometry, including the chip.
- [[Map Plan]] lists a 1 × 1.5 × 0.4 stud block for the reader on the wall beside the vault. The current gold card stand-in in [KeycardService](../../../Game/src/server/Services/KeycardService.luau) is 1 × 0.7 × 0.1 studs. If keeping those card dimensions, allow extra room for its short edge in the finished slot.
- The reader is shown locked. Keep the lens separate so that it can turn green when the vault opens. Confirm the tagged part with Coding and the mount with Map Building. Check the card against the [manager's back](../../Reference%20Images/characters/civilian_manager.png) as described in [[Technical Architecture]].

Independent visual review scored this sheet 24/26 on the applicable LihFolk model rubric criteria (V1–V6 and V8). The model has yet to be tested in the game.

## First prompt

Inputs were the bank lobby and baked vault door preview, in that order.

```text
Prop reference sheet for a Roblox game, cartoon classic bank heist theme, Saturday-morning cartoon mood.
Chunky simple shapes, smooth surfaces, bright flat colours, very little fine detail.
One sheet, landscape, showing the SAME object four times side by side: front, left side, back, three-quarter.
All four views at the same scale, identical proportions, colours and details.
Orthographic look, no perspective, flat even lighting, plain white background, no shadows, no scenery, no text, no logos.
Simple enough to model as a low-poly game prop: no thin wires, loose parts or tiny details. Original design.

A chunky wall-mounted keycard reader with one big red light and a slot, shown with its oversized gold keycard beside it.

Adapt the attached approved BananaHeist bank art into the next game prop turnaround. Use the first image for the bank's deep emerald and polished gold accents and friendly 3D finish. The second is the matching vault door, borrow its soft satin blue-grey steel casing and rounded bevels. ONLY the keycard reader and the matching gold keycard in the output. No door, room, wall, characters, UI, diagrams or decorative marks.

One very wide clean landscape strip of FOUR GROUPS. Each group shows the identical PAIR of items from a different angle. Position one reader and its separate card immediately to its right with a small clean white gap. Give groups more whitespace between them. Battery-free wall unit with flat back. Pure white seamless background. No cast shadows. Four reader tops level and four bases on one line, card bottoms level with the reader bottoms. No overlap. Use same scale throughout. All items fully visible.

READER: A simple upright rounded rectangular block, about 1.5 times taller than wide and about 0.4 as deep as wide. Chunky satin blue-grey steel shell with softly radiused corners and a deep emerald green inset faceplate. The sole focal point high on the face is ONE satisfyingly big glossy candy-red domed circular indicator light with a thick smooth gold bezel, like a jewel. A single wide, deep black horizontal card slot below the light with a softly rounded gold surround, wide enough to accept the card's short end. Keep slot and light centred and clearly separated. No extra buttons, no keypad, no screen, no screws or cables. Plain flat blue-grey back with a slightly inset slate mounting panel. 

GOLD KEYCARD: The manager's oversized, eye-catching golden yellow card. Sturdy gold rounded rectangle, horizontal landscape proportions 10 by 7, the same width as the reader and just under half its height. A smooth thick bevel around the edges gives it a solid toy appearance. Front face has just ONE large, simple embossed chip in pale gold on its left with a few chunky contacts. Back face has just one bold near-black horizontal magnetic stripe near its upper edge. Otherwise blank. No lettering, numbers, logos, icons or printed decorations.

Strict view order, left to right:
1. Straight FRONT elevation of reader (red light above gold-rimmed slot) with the front of the gold card to its right.
2. True LEFT SIDE profile of same reader with front facing left, red dome and gold slot lip projecting slightly. Beside this a slim vertical gold edge of the card seen exactly side-on, just under half as tall as the reader. This group will be narrow.
3. Straight BACK of the reader, flat blank slate blue mounting panel on steel shell, no red light or slot visible from behind. Next to it the back of the same gold card with its dark magnetic stripe.
4. FRONT THREE-QUARTER view of the reader and the chip side of the gold card to its right. Both turned the same way, showing front faces and right edges. Keep a margin after last card.

High quality, playful stylized 3D rendering like the provided references. Big, very clear shapes that read at a distance. Clean softly beveled edges, broad highlights, saturated bright colours, no thin detail and absolutely no labels.
```

## Revision prompt

Input was the first version of the pair.

```text
Refine this exact four-view cartoon prop reference sheet. The gold card must physically fit the opening when inserted short-end first. Make the following two small geometry corrections in the existing picture, preserving its excellent style and composition.

1. Make the gold keycard flatter and a little less tall in ALL FOUR views. Preserve the current long width of the card. Reduce its vertical height by one fifth (20 percent), making it a landscape credit card proportion, about 1.55 times as wide as tall. Reduce its thickness by a third. In the SECOND view make the edge-on golden card a slim upright golden line of the same new height as the others. Preserve its rounded corners, small gold chip on the front left with three block contacts, and black stripe only on the back. Keep every card bottom on the reader baseline.
2. Make the black horizontal aperture inside the gold slot surround on the reader a little WIDER AND TALLER. Keep the same outer width of the gold surround but slim the gold border slightly so the dark opening is generous. The black opening should clearly be a little WIDER than the short edge of the matching gold card and TALLER than the thickness of the card. On the original sheet the opening is about 160 wide and the card is 200 high. Aim for an opening about 185 wide and 40 high, card 250 wide, 160 high and only about 22 thick. Apply in both front and three-quarter views. 

Keep everything else just as it is in the supplied image including the single glossy red light, round gold bezel, emerald face, blue-grey steel rounded reader, flat back, relative sizes of readers and layout of the pairs on white. Same smooth, chunky, polished 3D cartoon style. Identical design across all views. Preserve generous white spaces between reader and card, between groups, and at both outer edges. Four complete separate PAIRS in one horizontal row, front, left profile, back, front three-quarter. No objects cropped. No text, numbers, measurements, logos, outlines, shadows, scenery or characters.
```
