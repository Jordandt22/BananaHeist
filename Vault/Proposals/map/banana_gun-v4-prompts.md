# Banana gun, proposal 4

[Four-view sheet](banana_gun-v4.png) for creator review. [Matching yellow BBs](banana_bb-v1.png) have a separate reference. The creator reopened the banana gun after [[2026-12-25 71 Banana peel reference approved]] and requested a Glock-like shape with a banana theme.

## Design

This proposal uses a straight, squared slide and an angled grip. A raised banana with brown tips and a curved peel detail on the grip carry the fruit theme. The wide orange ring, rounded shapes, orange trigger and green side button give it the cartoon look in [[map-prompts]]. The brown end cap now sits on the heel of the grip.

The [first pass on the new shape](banana_gun-v3.png) showed the button on both sides in the end views. Version 4 has a single button, visible on the right edge from the front and the left edge from behind.

## For 3D Modeling

Use the front view for grip width throughout. The rear view shows it a little wider. Check the shape against the monkey's hand. Keep the peel ridge broad enough to see in the game. The BB detail sheet illustrates the pellet finish and scale. Use this four-view sheet for the toy itself.

The [lobby](../../Reference%20Images/map/scene_lobby.png) supplied the rounded finish, the [monkey](../../Reference%20Images/characters/monkey.png) supplied the hand reference, and the [banana](../../../Art/out/Banana/preview/baked_threequarter.png) supplied the yellow curve and dark ends. LihFolk's *Art-Direction Nitpicks - The Principles Behind Them* guided the shape of the grip and its peel detail. The independent visual review scored the sheet 24/26 on the applicable criteria of the LihFolk model rubric (V1–V6 and V8). Hand fit still needs a check in 3D.

## Version 3 prompt

Inputs were the approved lobby, the approved monkey and the baked banana preview in that order.

```text
Prop reference sheet for a Roblox game, cartoon classic bank heist theme, Saturday-morning cartoon mood.
Chunky simple shapes, smooth surfaces, bright flat colours, very little fine detail.
One sheet, landscape, showing the SAME object four times side by side: front, left side, back, three-quarter.
All four views at the same scale, identical proportions, colours and details.
Orthographic look, no perspective, flat even lighting, plain white background, no shadows, no scenery, no text, no logos.
Simple enough to model as a low-poly game prop: no thin wires, loose parts or tiny details. Original design.

The creator's new direction for the BananaHeist banana gun: a banana-themed cartoon toy pistol with the instantly recognizable boxy silhouette of a compact Glock. Build that silhouette first, then give it bold banana styling. This is an original playful, brightly coloured vinyl game prop. Reference 1 is the approved lobby for bright colours, soft bevels and rendering style only. Reference 2 is the monkey player's hand scale and the clean turnaround layout only. Reference 3 is the in-game banana; use its ripe yellow crescent and chocolate-brown tips for the molded fruit motif and grip. Only the toy itself appears in this sheet.

SILHOUETTE. A long, straight, flat-topped rectangular slide with a blunt squared front, bevelled corners, and a short overhang above the grip at the back. Single slightly swept-back chunky handgrip with softly rounded heel. One generously rounded square trigger guard under the slide and a simple orange toy trigger. A wide tangerine-orange plastic safety ring projects a short distance outward from the flat front of the squared yellow nose. Small, dark orange recess in its centre. Keep the entire slide straight and squared like a Glock, no curved upper body, no banana sticking up on top. Familiar compact proportions but extra chunky and soft, made to sit in the monkey's small cartoon hand.

FRUIT IDENTITY. Bright banana-yellow slide across the top. On the broad visible left side of the slide, a beautiful bold molded relief of ONE small curved yellow banana with both brown tips, set in a shallow golden-orange recess running horizontally. Echo the crescent of reference 3, quite legible at small scale. Behind the banana use three broad simple diagonal grooves at the rear of the slide. Golden-yellow lower frame and chunky lemon-yellow grip that looks like a gently curved segment of a banana with one sweeping sculpted peel ridge and a cocoa-brown end cap wrapping around its heel like a banana tip. One round shiny leaf-green toy button on the left side of the frame just above the grip. The grip, single button, orange ring, fruit detail and matching brown heel should feel designed together. No lettering, no manufacturer markings, no numbers or logos, no small mechanisms, no black metal, no realistic textures, no screws, no gritty details. Very clearly a fun toy. Soft clean form shading with gentle broad highlights on saturated molded plastic.

Show exactly four complete instances of the IDENTICAL toy, same scale, on ONE wide landscape row on seamless pure white. Broad margins and clear white gaps between silhouettes. Order from left:
1. Narrow true FRONT end-on, looking directly into the toy's circular orange ring centred on the yellow rectangular front face, grip underneath.
2. Full LEFT side profile pointing horizontally LEFT, with the straight rectangular upper slide, yellow banana relief with two cocoa tips, three grooves, round green button, orange trigger in a squared guard and swept yellow grip with brown heel clearly visible.
3. Narrow straight BACK end-on, rear of the yellow slide and yellow grip with brown heel. No orange front opening visible here.
4. Front THREE-QUARTER showing that SAME left side with banana and button plus the orange opening angled towards viewer's left.
Keep all four flat tops aligned and all four heels on one line. Full prop in every view. No pellets on this first sheet, no hands, no characters, no bank or background objects, no labels or dividers, no outlines, no cast shadows or ground plane.
```

## Version 4 prompt

Input was the first pass on the new shape, version 3.

```text
Make two tiny local consistency fixes to this four-view BananaHeist toy turnaround sheet. There is a SINGLE green button on the toy's left side. The two narrow views mistakenly show a green bump on BOTH edges. Correct these two spots only.

1. FIRST drawing from left, the straight FRONT end view. Remove ONLY the little green bump on the far LEFT edge of this drawing at x=4% y=46% of the entire canvas. Retain the little green bump on the RIGHT edge of this first drawing.
2. THIRD drawing from left, the narrow REAR end view. Remove ONLY the little green bump on the RIGHT edge of this drawing at x=63% y=46% of the entire canvas. Retain the little green bump on the LEFT edge of this third drawing.

Replace just those two unwanted bumps with the continuous smooth yellow edge of the toy and pure white background beyond it. The two remaining bumps will be on opposite edges, both facing inward toward the second drawing. Keep the two large round apple-green buttons on the broad SIDE and THREE-QUARTER drawings untouched. Each of the four views must now show ONE green button each.

Preserve absolutely everything else from the input. Keep the precise white landscape framing and layout, identical positions and silhouettes apart from those two tiny bumps, three rear grooves, brown-tipped banana detail on each visible side, orange front ring, yellow grip, brown base, bright colouring, smooth cartoon 3D rendering. No other changes, no shadows, text or extra objects.
```
