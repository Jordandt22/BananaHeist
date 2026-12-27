# Guard gun approved and in the place

The creator approved the guard gun's look. It replaces Coding's plain block, saved as version 112.

![[guard_gun.png]]

- `ServerStorage.Props.GuardGun`, model 115796016587872, `Art/build/GuardGun.py`. One mesh, 7,230 triangles, barrel to -Z.
- **Size: 1.36 studs long**, shorter than the block's 1.6. At 1.6 the grip came out through the back of the round and the burly guard's hand. `PropScale` applies to it as to the baton: 1.15 for the round guard, 1.5 for the burly one.
- The attachment `Grip` sits 0.0765 studs to the gun's right, for the same reason. Keep that when the model is swapped.
- **Two sights, each with a notch in the middle**, which fits the front, side and back views of the picture. From an angle they look like four small blocks.

## Tested

- In Blender, all three guards aiming: the gun goes into no arm or body.
- In Play, guards and player held still by script 19 studs apart: all three draw the gun at two and three stars, it sits exactly on the hand's grip point at the right size, and the shots take health. No script errors.
- Not tested: guards that move freely while aiming, two players, a phone.

## Open

- The first time a guard drew the gun it was plain grey for a moment, while its textures loaded. Loading them at the start should fix that; passed to Coding, not tried.
