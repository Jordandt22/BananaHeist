# Black boots in the place

The creator approved the model ("Approve the boots"). The black boots are textured, uploaded and in Banana Heist since version 158, as `ReplicatedStorage.Cosmetics.Boots`, so the shop's plain stand-in boots are no longer used. Not published. The reference is in [[2026-12-26 239 Black boots reference approved]].

- **Model:** 76040725277555. Two meshes, `LeftFoot` and `RightFoot`, 3,528 triangles each, sharing one 512 texture. Mesh and map ids are in `Art/assets.json`.
- **Different from the reference picture:** a bit wider and longer, because the monkey's feet have to fit in, and the laces go round less far.
- **Tested on a player** (alone, on a computer, in a private room): standing, walking, sprinting, a roll, a jump and crouching. They do not slip on the feet (0.00002 studs). Standing, the soles are on the road and the monkey is not taller. No script errors from the game. Pictures: `Art/out/Boots/in_game.jpg`.
- **In the game's light** they are properly black, in sun and in shade, and the yellow laces show from 35 studs away.
- **The toe dips into the road** for a moment at every push-off, about 0.1 studs deeper than the bare foot, which already does that. Left as it is.
- **While crouch-walking an arm goes through the boot** and fingers show under the sole. The boots are not the cause: with bare feet the hand is inside the foot too, in 242 of 271 frames measured. The crouch is made by code until there are real animations, and it does not move the arms. Coding knows.
- **Not tested:** buying them, the shop's own preview, a phone, two players.
- **Icon:** made by 3D Modeling 2, waiting for the creator's yes.
- **Console:** "No asset content representation found" for 94910958555478, probably the boots' new texture pack; they drew correctly.
