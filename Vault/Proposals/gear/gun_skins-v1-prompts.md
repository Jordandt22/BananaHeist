# Banana gun skins, proposal 1

[Three-colour sheet](gun_skins-v1.png) · [Game model used as the source](../../../Art/out/BananaGun/preview/baked_threequarter.png) · [Default yellow in game lighting](../../../Art/out/BananaGun/in_game.png)

The last item in [[gear-prompts]] calls for one colour sheet. These three finishes await creator review. Use the current model from [[2026-12-26 108 Banana gun with a longer barrel and warmer yellow]] for all three. The sheet shows surface changes only. Retain the original mesh, orange toy tip and trigger, green button, brown grip cap and curved banana badge.

| From left to right | Finish | What to check in game |
|---|---|---|
| Gold | Polished gold body, grip and badge with amber recesses | Keep the reflective finish distinct from the standard yellow in shade. |
| Unripe | Lime peel, lighter badge and darker leaf-green details | Make sure the green button and banana outline stand out against the body. |
| Overripe | Warm yellow with scattered brown spots of different sizes | Keep the badge and three grooves clear. Treat the spots as flat markings. |

## Visual review

LihFolk’s *Hand-Painted and Stylized Texturing* informed the difference between the metallic and satin finishes. Use the highlights as a lighting reference for gold. Check how each skin reads in sunlight and shade before signing off the in-game materials.

Independent visual review scored the colour sheet 9.6/10 on V1–V6 and V8 of the LihFolk model rubric. All three finishes read distinctly and retain the shared accent colours. The gold finish needs reflected highlights to stay distinct from the original yellow.

## Built-in image generator prompt

The [current three-quarter render](../../../Art/out/BananaGun/preview/baked_threequarter.png) was the sole image input. The item brief specifies three colour variants in the same pose.

```text
Prop reference sheet for a Roblox game, cartoon classic bank heist theme, Saturday-morning cartoon mood.
Chunky simple shapes, smooth surfaces, bright flat colours, very little fine detail, friendly and silly, no gore, no realistic weapons.
One panoramic landscape COLOUR sheet showing THREE copies of the SAME prop side by side in the exact matching three-quarter angle from the supplied game render.
All three copies at the same scale with identical proportions, pose and sculpted details. Only the surface colours and finishes vary.
Orthographic look, no perspective, flat even lighting, plain white background, no shadows, no scenery, no text, no logos.
The whole object is visible with clear space around each view. Original design, not based on any existing franchise.
Simple enough to model as a low-poly game prop: no loose strands, thin straps or floating parts.

The same cartoon banana gun in three colour skins side by side, identical shape: gold, green unripe banana, and spotted overripe banana.

Use the one input picture of our actual BananaHeist game prop as the unchanging source. Make a direct three-way colour comparison, like three instances of that very same mesh with the same camera. Exactly THREE complete identical left-facing toys on a white panoramic 3:1 sheet in ONE horizontal row with clear white margins between items and around the outside. Make them large, evenly spaced, precisely aligned on the same baseline. Maintain the source's slight front three-quarter angle with the near side, upper surface and round orange toy opening clearly visible, and handles all extending down and to the right. Keep the whole silhouette of each identical to the input including the length of the projecting orange tip, upper rounded rectangular body, low top bump, the smiling curved banana relief with dark brown ends in its recessed border, exactly THREE diagonal grooves near the rear, one round green button, the orange trigger, open rounded guard, curved peel seam on the grip and dark brown grip end cap. All sculpted details on all three should match the image. Do not reshape or add objects. The orange toy tip and trigger, green button and brown grip cap are shared across all three.
From left to right:
1) GOLD. Give the upper housing, lower body, grip and raised banana beautiful polished metallic trophy-gold surfaces. Rich amber shaded edges and broad, softly curved pale gold reflective highlight bands make this read clearly as precious metal even at small size. Deeper gold in the recesses, bright gold on the banana badge. Smooth and clean, no glitter, no sparkles, no engraved decoration. Keep the small coloured toy accents described above.
2) GREEN UNRIPE. Fresh unripe banana peel green on the body and grip with a gentle shift from vivid yellow-green lime on the light side to leaf green at edges. Slightly deeper green lower body and groove recesses, bright pale lime banana relief with brown tips. Matte satin toy material, no spots. Keep the round button a deeper contrasting forest green.
3) SPOTTED OVERRIPE. Satin ripe banana-yellow with warm amber edges, scattered clusters of irregular chocolate-brown ripening freckles and a few larger soft-edged brown spots on the yellow housing, grip and raised yellow banana. Mix medium and small spot sizes, naturally scattered, uncluttered. Keep plenty of yellow and preserve the badge silhouette and grooves. Smooth skin with flat painted markings. No holes, bumps or decay.
Clean, cheerful 3D cartoon palette. No fourth prop, no alternate camera angles, no labels, text, swatches, effects, hands, characters, stands, borders or extra parts.
```
