# Bazooka in the place

The creator asked for a thicker bazooka and chose the thickest of two ("B, extra thick"). It is textured, uploaded and in the place, saved as version 148, not published. It replaces the plain yellow tube and answers [[2026-12-26 225 Bazooka waits for the creator]]. The reference is in [[2026-12-26 182 Banana bazooka reference approved]].

![[Bazooka in game 2026-12-26.jpg]]

In the large picture the shop's glasses and shoes are taken off, because those are still stand-ins. They show in the small ones, and so does a copy of the rocket, stopped for the picture.

- **In the place:** `ServerStorage.Props.BananaBazooka`, a Tool with `Handle` (the launcher) and `Rocket`. In the handle are the attachments `Muzzle`, `BackBlast`, `RightGripAttachment` and `LeftGrip`. No code change: Coding's bazooka uses it by itself. Coding put in the arm pose that fits it.
- **Model:** 134551094920115. Launcher 9,180 triangles, rocket 3,162; together 4.8 studs long. The tube is about twice as thick as in the reference picture; the rear opening and the grips grew less. Mesh and map IDs in `Art/assets.json`.
- **Tested in Play, one player in a private room, no script errors:**
    - On the shoulder while standing, walking, sprinting and crouching, with the empty and the full duffle. It does not touch the head in any pose looked at.
    - The rocket starts at the front of the tube, flies nose first and blows up. The tube is empty for 2 seconds, then the next rocket is in it.
    - Knocked down, the bazooka goes away. Key 1 swaps to the banana gun.
- **Small faults, left as they are:** while crouching the duffle comes up with the back, so the rear end of the tube goes into the bag, a bit with the empty one and all of it with the full one. While walking and sprinting the tube points 13 to 19 degrees down. Both are only looks; Coding knows. The first seconds it can be white, until its textures have loaded.
- **Still a stand-in:** the bazooka's icon in the toolbar and the shop.
- **Not tested with this model:** several players, a phone, breaking wall sections and the counter.
