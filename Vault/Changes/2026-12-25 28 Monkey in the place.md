# Monkey in the place

The player monkey is in the place Banana Heist (version 20) as `ServerStorage.Characters.Monkey`. It is only stored there: players do not use it until Coding has tested it.

- Uploaded with the creator's OK as model 121479088061521: 11,787 triangles in the 15 R15 parts plus a `Tail`, sharing one 1024 texture set. All IDs are in `Art/assets.json`.
- Tested in Play as a stand-alone character: the soles sit on the floor (HipHeight 1.095), it walks upright with the standard R15 walk (507777826), and the tail stays attached. Not tested: as a player's character, holding a tool, and the tail bones moving during Play (they were bent in Edit mode only).
- The tail has its own bones, `Tail1` (in `LowerTorso`) to `Tail5`. `Tail1` was imported turned 180 degrees: a negative X angle on it tips the tail down, a positive one lifts it.
- At rest the arms hang 21 degrees out and the thumbs point forward, so the hands clear the legs.
- A bag on the back: at rest there are only about 0.2 studs before the tail's curl, and the head overhangs the back from 2.2 studs up. With `Tail1` tipped down 60 degrees, a bag from 1.45 to 2.2 studs above the feet (0.75 high) fits, 2 wide and 1.4 deep. See [[Characters]].
- Differs from the sheet: seen from straight behind, the tuft of hair looks round. In Studio's light the tan looks a little yellower than on the sheet.
- `Art/kit/rig15.py` and `Art/kit/rig15_place.luau` now accept extra meshes with their own bones.
