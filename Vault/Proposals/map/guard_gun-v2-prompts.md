# Guard stun blaster, proposal 2

[Four-view reference sheet](guard_gun-v2.png) for creator review. This version is a fictional stun blaster with a convex glass lens. The built-in ImageGen tool used the [round guard](../../Reference%20Images/characters/guard_round.png) for hand proportions and the [lobby](../../Reference%20Images/map/scene_lobby.png) for the cartoon finish. Grip size is a visual estimate.

## Art direction

- Keep the compact profile and matte black grip from the brief.
- Give the lens one clear highlight so it reads against the dark casing.
- Use broad bevels and simple ribs that will carry over to a low-poly model.

LihFolk’s *Low-Poly and Stylized Modeling* guided the simplified shapes, and *Hard-Surface Modeling* guided the rounded casing edges.

## Visual review

Three independent reviewers agreed on all seven applicable visual criteria in the LihFolk model rubric. The sheet scored **8.8/10** (23 of 26 weighted points). The end views can resemble a flashlight at thumbnail size. The side and three-quarter views show the shape most clearly.

| Criterion | Weight | Median out of 2 |
| --- | ---: | ---: |
| V1 Silhouette at thumbnail size | 3 | 1 |
| V2 Shape hierarchy | 2 | 2 |
| V3 Proportions | 2 | 2 |
| V4 Edge treatment | 2 | 2 |
| V5 Clean shading | 2 | 2 |
| V6 Palette | 1 | 2 |
| V8 Match to the guard | 1 | 2 |

The four silhouettes measure 621, 620, 621 and 621 pixels high on a 2171 × 724 canvas. The front silhouette is 283 pixels wide and the rear is 271. Use one common width when modeling the casing. Mesh checks and an in-hand fit test apply to a future model.

## Generation prompt

```text
Create an original cartoon prop design sheet for a Roblox bank heist game. Show a single fictional handheld stun blaster, a playful piece of retro-futuristic security equipment with a solid smoky glass lens. Render it as the same polished low-poly 3D game prop from four angles. Use the first image only for the size of the guard's broad cartoon hand and the turnaround format. The second image is a reference for the clean classic cartoon art direction. Draw only the gadget.

The design is compact, bold, and unmistakably imaginary. A short, smoothly bevelled squared dark gunmetal upper casing with a large round convex graphite glass lens set into a thick rounded square bezel at the front. Give the dark lens a soft crescent-shaped reflection in cool grey. An uninterrupted sweep of gunmetal down the side with three broad slanted inset marks close to the back. Plain closed rounded-square black end cap at the rear. Two low moulded bumps on top like stylized sights. Soft matte black lower body with a gently angled, subtly ribbed rubber grip just big enough to fill the guard's fist, a single chunky curved trigger inside a roomy rounded rectangular loop. Light grey-white negative space inside the loop. The main material contrast is cool dark gunmetal against charcoal black, with the grip the darkest. Keep the grip texture simple. No colourful trim, branding or ornament. Smooth, simple, softly chamfered shapes, few parts and no fussy details.

One panoramic 3:1 white landscape sheet. Exactly FOUR complete silhouettes in a single horizontal row. Same scale, matching heights, grips all ending on the same baseline and upper casings all at the same height. Rotate the very same model about its vertical axis. All details, shapes and colours stay identical. Level orthographic camera, zero perspective. From left to right:
1. Straight FRONT, narrow and symmetric, looking at the large dark glass lens.
2. Pure LEFT SIDE profile, lens end facing left.
3. Straight BACK, as narrow as the first view, closed flat rear cap and back of grip visible.
4. FRONT THREE-QUARTER with the lens pointing to the left and toward us, showing the same left side as view two.

Flat even lighting, soft form shading only, crisp edges, white space between all silhouettes, generous enough outer margins to avoid cropping. Pure white background. No shadows, floor, reflections on the ground, human figures, hands, loose parts, wires or scenery. No text, logos, labels, dimensions, watermarks, frames or dividing lines.
```
