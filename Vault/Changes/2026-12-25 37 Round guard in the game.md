# Round guard in the game

The round guard is in the place Banana Heist (version 24) as `ServerStorage.Characters.Guards.Round`. Each patrol route now gets the tall or the round guard at random.

- The creator approved his look on 2026-12-25. Uploaded as model 84398106377658: 14,138 triangles in 15 R15 parts sharing one 1024 texture set. All IDs are in `Art/assets.json`.
- 4.8 studs tall. His arms rest 35 degrees out, not 12 like the tall guard's, because they would sink into his belly.
- After the approval his smile changed from paint to a thin shape, with the same line and place. Roblox simplifies a model a few studs away, and that broke the painted line up.
- Tested in Play: he patrols and chases, the "!" sits above his head, his arms never entered his belly in the recorded steps, and the game logged no errors. The "?" was not seen, and neither was him knocking a player down.

**Not right yet, on both guards:** the walk and run clips (507777826 and 507767714) move the hips up and down about 0.65 studs whatever the length of the legs. While moving, the round guard's shoes sink up to 0.43 studs into the floor and float up to 0.29; the tall guard's sink up to 0.31 and float up to 0.83. Standing still, both are right. [[2026-12-25 22 Tall guard in the game]] measured the tall guard before he had these clips. The measurements and a suggested fix are with Coding.
