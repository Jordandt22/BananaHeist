# Round vault door, proposal 1

[Four-view prop sheet](vault_door-v1.png)

The built-in image generator used the [approved vault room](../../Reference%20Images/map/scene_vault.png) for the design and the [approved lobby](../../Reference%20Images/map/scene_lobby.png) for the finishes. The brief is in [[map-prompts]].

## For 3D Modeling

- The sheet shows the swinging door and its hinge. The doorway surround belongs to the room. Coordinate the fit with Map Building using [[Map Plan]]. The current 10 by 10 stud opening is a square placeholder.
- Use the front view for the six spokes with ball ends and the pattern of eleven visible domed bolts. The hinge occupies the three o’clock position on the brass ring. Leave that position clear. The original prompt asked for twelve bolts.
- Use one vertical hinge with a steel barrel and brass caps, on the right looking at the wheel, on the left from behind. The side view shows the projecting handle and slab thickness. The proposed rear panel is plain steel with a shallow concentric inset.
- For movement, keep the wheel distinct from the door and use the vertical hinge axis for the swing. The LihFolk notes *Modeling Weapons and Props* and *Low-Poly and Stylized Modeling* guided the moving parts and simplified forms.

## Generation prompt

```text
Prop reference sheet for a Roblox game, cartoon classic bank heist theme, Saturday-morning cartoon mood.
Chunky simple shapes, smooth surfaces, bright flat colours, very little fine detail.
One sheet, landscape, showing the SAME object four times side by side: front, left side, back, three-quarter.
All four views at the same scale, identical proportions, colours and details.
Orthographic look, no perspective, flat even lighting, plain white background, no shadows, no scenery, no text, no logos.
Simple enough to model as a low-poly game prop: no thin wires, loose parts or tiny details. Original design.

A huge round bank vault door, much taller than a person: thick steel with a brass rim, a big spoked wheel handle in the middle and large round bolts, mounted on one heavy hinge.

Extract just the solid swinging circular door on the LEFT of the FIRST reference picture and create a horizontal 3D model turnaround sheet of that door leaf. Include its single attached hinge. Use image 1 for exact prop design, image 2 for the same game's softly rounded shapes, gold finish and bright polished cartoon shading only. Remove all scenery. No doorway, no outer doorframe, no wall, no hole, no supports, no fruit or other objects.

Keep the approved door's iconic proportions and simple construction. The body is one thick upright circular solid slab of cool blue-grey steel. Smooth rounded bevel on the circumference. One broad raised golden brass annulus on the FRONT face with exactly twelve evenly spaced large round domed brass bolt heads positioned like the twelve hours on a clock, one at the very top and one at the very bottom. Inside the ring, a circular recessed blue-grey steel panel. A proud golden central hub with a round cap, and SIX stout radial gold handles with ball ends at 12, 2, 4, 6, 8 and 10 o'clock. The six rods form a star-shaped vault wheel with NO outer hoop, exactly as in image 1. Its overall diameter is just under half the door's diameter. Keep the wheel upright, concentric and seated on the front face. Single heavy vertical barrel hinge attached midway up the RIGHT edge in front view. The hinge is half as tall as the door, with two thick stacked steel cylinders, one gold cap at the top and one at the bottom. Keep the hinge firmly connected to the slab. Rear of the door is simple smooth steel with one shallow concentric circular steel inset, no wheel or gold studs on the back. No additional hardware.

Four isolated full views from left to right in ONE horizontal row, as though turning one identical 3D model about its vertical axis:
1. Straight FRONT view. Perfect circle. Gold handle at centre, brass bolt ring, hinge on viewer's right.
2. True LEFT SIDE profile, 90 degrees edge-on, the face points LEFT on the page. A narrow vertical steel slab seen exactly from the edge, the thin gold front rim and projecting hub with the handles in profile on the left. The hinge is on the far edge, hidden behind the slab from this angle.
3. Direct BACK view. Full circular plain steel rear face with an inset disk. Hinge on viewer's LEFT in this view. No handle, no brass bolts on the rear panel.
4. FRONT THREE-QUARTER view, turned about 35 degrees, clearly show the same wheel with six arms, the same rim with twelve domed bolts, the thick steel edge and the hinge at the right. Keep the object upright throughout, at eye level, no pitch or roll.

Ultra-wide landscape composition about 3.6:1. All four objects have exactly the same total height, tops and bottoms aligned. Allocate less width to the narrow edge-on view. Keep generous white margins around the entire sheet with clear white gaps between every object. Every part of every door including the hinge is fully visible within frame. Warm, bright, soft-edged brass and satin cool steel, clean smooth highlights without hard reflections. Pure white background. No floor shadows, labels, text, numbers, captions, diagrams, watermarks or dividers.
```
