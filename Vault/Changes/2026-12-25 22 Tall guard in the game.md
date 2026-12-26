# Tall guard in the game

The tall guard is in the place Banana Heist (version 16) as `ServerStorage.Characters.Guards.Tall`, and the guards on both patrol routes now use him instead of the grey dummy.

- Uploaded model 138012690298280, 10,562 triangles in 15 R15 parts sharing one 1024 texture set. All IDs are in `Art/assets.json`.
- Tested in Play: his soles stay within 0.003 studs of the floor (HipHeight 2.24), both guards walked their whole route, no part came off, and the "?" sits just above his cap. A real spotting and a chase were not tested.
- He glides for now, because guards have no walk animation in the code yet. Played as a test, the standard R15 walk bends him cleanly.
- Differs from the sheet: the inner dish of the ears barely shows, the collar points are shorter, the sleeves have a turned hem, and his arms rest 12 degrees out from his sides. All seven humans rest the same way, so animations look alike.
- The method for the other humans: `Art/kit/rig15.py` cuts and weights the baked model, Roblox imports it as a complete R15 character, and `Art/kit/rig15_place.luau` finishes it in Studio.
