# Map reference prompts

Two kinds of picture: **scenes** (a look and colours for Map Building to aim for) and **props** (sheets for 3D Modeling). Send the matching style block followed by one item's text. Save approved images to `Vault/Reference Images/map/<name>.png` and tick the checklist. Nothing is approved until the creator says so. Layout and sizes are in [[Map Plan]].

## Scene style block

```
Concept picture for a Roblox game, cartoon classic bank heist theme, Saturday-morning cartoon mood.
Chunky simple shapes, smooth surfaces, bright flat colours, very little fine detail, friendly and silly.
One landscape picture, seen from a raised three-quarter angle so the floor, walls and main pieces are all visible.
Flat bright lighting, no characters, no text, no logos.
Buildable from simple blocks and cylinders in Roblox. Original design, not based on any existing franchise.
```

## Prop style block

```
Prop reference sheet for a Roblox game, cartoon classic bank heist theme, Saturday-morning cartoon mood.
Chunky simple shapes, smooth surfaces, bright flat colours, very little fine detail.
One sheet, landscape, showing the SAME object four times side by side: front, left side, back, three-quarter.
All four views at the same scale, identical proportions, colours and details.
Orthographic look, no perspective, flat even lighting, plain white background, no shadows, no scenery, no text, no logos.
Simple enough to model as a low-poly game prop: no thin wires, loose parts or tiny details. Original design.
```

## Scenes

### Lobby (`scene_lobby`)

```
The lobby of a small classic bank: a wide room with four fat marble columns, a long teller counter with one open gap, queue posts with thick red ropes, a checkered marble floor, tall windows and a double front door with brass handles. Dark green and gold accents.
```

### Vault (`scene_vault`)

```
The vault room of a cartoon bank that stores bananas: a wide shallow room with steel and brass walls of deposit boxes, a huge round vault door standing open, and big piles and crates of bright yellow bananas.
```

### Outside front (`scene_front`)

```
The street front of a small classic bank: stone steps, two chunky columns, a double front door, tall windows, a sidewalk and road, and a narrow side alley with a plain side door.
```

## Props

### Round vault door (`vault_door`)

```
A huge round bank vault door, much taller than a person: thick steel with a brass rim, a big spoked wheel handle in the middle and large round bolts, mounted on one heavy hinge.
```

### Getaway van (`van`)

```
A chunky getaway van for monkey bank robbers: rounded body, deep blue-grey paint with a banana-yellow stripe, big wheels, small front windows, two rear doors. No writing or number plate.
```

### Banana crate (`banana_crate`)

```
A sturdy open wooden crate heaped with big bright yellow bananas.
```

### Loot bag (`loot_bag`)

```
A small, low backpack-style canvas loot bag, much wider than it is tall (about two and a half times), stuffed full, with a few banana tips poking out of the top and two short wide straps flat against the back. It sits low on a monkey's back, under its big head and above its tail.
```

### Vault drill (`drill`)

```
A big silly vault drill: chunky orange body, thick silver drill bit, a flat round plate that clamps to the door, two fat handles and one large red light.
```

### Keycard reader and keycard (`keycard`)

```
A chunky wall-mounted keycard reader with one big red light and a slot, shown with its oversized gold keycard beside it.
```

## Player items

Held by the monkey, so attach `characters/monkey.png` and size each item for its hands.

### Banana gun (`banana_gun`)

```
A silly cartoon pistol with a modern square semi-automatic handgun silhouette (a boxy top slide, angled grip, trigger and trigger guard), made out of a banana: the slide is a chunky bright yellow banana with a slight curve and a brown tip at the back, the grip and trigger are brown like a banana stem, with a wide orange muzzle ring. Oversized and toy-like, never realistic metal. No brand markings or text.
```

### Banana peel (`banana_peel`)

```
A single slippery banana peel lying flat on the floor, four thick floppy flaps spread out, bright yellow outside, cream inside, a small brown stem. Big enough for a guard to slip on. Shown as an object on its own; the four views are front, side, top and three-quarter.
```

## Guard items (version 2)

Guard weapons are realistic (creator, 2026-12-26), unlike the players' silly ones. Held by a guard, so attach one of the guard pictures from `characters/` and size each item for its hands.

### Guard baton (`guard_baton`)

```
A realistic security guard baton: a straight matte black baton with real-world proportions, a ribbed black rubber grip, a small round end cap and a slim hand guard ring above the grip. Plain black and dark grey only, no gold or bright colours. No straps or cords.
```

### Guard pistol (`guard_gun`)

```
A realistic modern security guard handgun: a compact semi-automatic pistol with a square slide, textured grip, trigger and trigger guard, and simple sights. Matte black and dark gunmetal grey, real-world proportions. No brand names, logos or text.
```

## Checklist

Do `scene_lobby` first and give it to the later prompts as the style reference.

| Name | Approved |
|---|---|
| `scene_lobby` | Yes, 2026-12-25 |
| `scene_vault` | Yes, 2026-12-25 |
| `scene_front` | Yes, 2026-12-25 |
| `vault_door` | Yes, 2026-12-25 |
| `van` | Yes, 2026-12-25 |
| `banana_crate` | Yes, 2026-12-25 |
| `loot_bag` | Yes, 2026-12-25 |
| `drill` | Yes, 2026-12-25 |
| `keycard` | Yes, 2026-12-25 |
| `banana_gun` | Yes, 2026-12-25 (the all-yellow version) |
| `banana_peel` | Yes, 2026-12-25 |
| `guard_baton` | Yes, 2026-12-26 (side handle, navy with brass bands) |
| `guard_gun` | Yes, 2026-12-26 |
