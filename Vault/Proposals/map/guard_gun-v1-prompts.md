# Guard cork gun, proposal 1

[Four-view reference sheet](guard_gun-v1.png) for creator review. Built-in ImageGen used the [round guard](../../Reference%20Images/characters/guard_round.png) for hand proportions and the [bank lobby](../../Reference%20Images/map/scene_lobby.png) for the cartoon finish.

## Modeling notes

Use the left profile for the trigger guard depth and rear cap height. Use the front view to center the cork and the grip. The exposed cork has a few stylized speckles. Use one pattern across all views of the model. Check finger clearance with the guard rig when sizing the grip.

LihFolk’s *Hard-Surface Modeling* informed the broad, softly rounded rims. *Low-Poly and Stylized Modeling* informed the exaggerated funnel and slightly tilted grip.

## Visual review

Three independent reviewers agreed on all seven applicable visual criteria from the LihFolk model rubric. The sheet scored 23/26 (8.8/10). Mesh and Studio checks apply to a future model.

| Criterion | Weight | Median (out of 2) |
| --- | ---: | ---: |
| V1 Silhouette at thumbnail size | 3 | 1 |
| V2 Shape hierarchy | 2 | 2 |
| V3 Proportions | 2 | 2 |
| V4 Edge treatment | 2 | 2 |
| V5 Clean shading | 2 | 2 |
| V6 Palette | 1 | 2 |
| V8 Match to the guard | 1 | 2 |

The wide muzzle obscures much of the trigger guard when viewed end-on. The side and three-quarter views show the toy most clearly. The four silhouettes measure 572, 567, 574 and 567 pixels tall on a 2172 × 724 sheet. The front trigger guard appears slightly higher than in profile, and a few cork speckles shift.

## Generation prompt

The first input was the round guard. The second was the lobby.

```text
Adapt the first reference sheet into a prop turnaround for the little toy cork popper carried by this bank guard. Output ONLY the prop on a pure white background. Use the first image for the guard's chunky hand proportions, navy-and-brass color cues, soft cartoon rendering style and view order. The second reference is only for the Saturday-morning cartoon bank-heist art style. Leave out absolutely all characters, hands and scenery.

One ultra-wide landscape 3:1 reference sheet for a low-poly Roblox game, in a single horizontal row of exactly FOUR separate views of ONE identical original 3D toy. Preserve the same scale, baseline, muzzle center height, band count, grip size and proportions across all views. Leave clean even white gaps between the silhouettes and comfortable outer margins. Frame closely and keep the whole objects visible. Orthographic projection, zero perspective, level camera. Rotate the SAME toy around its vertical axis only.
Left to right:
1. Perfect straight FRONT looking into the wide round muzzle. Centered tan cork disk inside a navy lip and brass ring, brown handle below.
2. Perfect LEFT SIDE elevation with muzzle pointing horizontally to the left. Show the full length of the cork, the flared bell profile and the open trigger guard.
3. Perfect straight BACK. See the plain smooth domed navy breech centered inside the larger navy bell and brass outer rim behind it, and the back of the grip. No cork visible from behind.
4. FRONT THREE-QUARTER view with muzzle pointing left and toward the viewer, showing both the oval tan cork face and the full side of the grip and trigger. Keep it level.

Design a silly, short, stout, one-handed toy pistol shaped like a tiny cartoon blunderbuss. One exaggerated focal feature: a comically wide round trumpet-shaped funnel barrel with a thick softly rounded lip. One unmistakable oversized light warm tan bottle cork stopper plugged snugly into the muzzle, broad flat outer face, short tapered sides widening outward, sticking out prominently. Only a few simple darker tan flecks to suggest cork. Absolutely no cord. Deep lively navy-blue barrel with a generous smooth flare and short round-ended navy body. Exactly two chunky molded brass-colored bands: one around the wide muzzle rim and one around the narrow throat where the funnel meets the body. The plump chestnut brown grip sweeps slightly back with a rounded heel and is just long enough for the guard's broad fist to wrap around. A short curved brass-colored toy trigger inside a roomy thick rounded navy D-shaped trigger guard with clear white space inside. Simple, compact and friendly. The round flared silhouette must be very distinct from a rectangular yellow banana gun.

Clean, smooth, matte toy materials, bright flat colors, restrained soft form shading on bevels only, even lighting, crisp contour, no ink outlines. Easy to build from a few solid low-poly shapes. No realistic metal, gun hardware, small parts, loose pieces, screws, wires, strings, sights, banana motifs, decorative emblems or patterns. Absolutely no text, logos, labels, frames, dividers, ground, cast shadows, contact shadows or reflections. Just the same colorful toy four times on pure white.
```

## Selected refinement

Input was the initial four-view sheet.

```text
Edit the four-view toy sheet in place. Keep the exact same design. Make a visible correction to the THIRD drawing from the left (the back view): SHRINK the small navy round bump in its center by 18%, keeping it centered, to match the small back of the toy in the side profile. Preserve the full size of the big bell and outer gold ring. Make that third brown handle 12% narrower, symmetric, so its base is as wide as the first brown handle's base. Keep the height. The viewer should see identical silhouettes in views one and three. Keep the other views and all other details intact. Keep the tiny bit of navy trigger guard below the front brass circle in view one extending down until it is level with the bottom of the trigger guard in view two.

Landscape, single straight row with four full views, equal white margins at left and right, single solid white background. Same orthographic toy model, identical color palette and surfaces. No writing, numbers, diagrams, linework, shadows or new elements.
```
