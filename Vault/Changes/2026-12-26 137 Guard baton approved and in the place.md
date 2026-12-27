# Guard baton approved and in the place

The creator approved the baton's look and its larger sizes for two guards. It replaces Coding's plain block, saved as version 100.

![[guard_baton.png]]

- `ServerStorage.Props.GuardBaton`, model 121915662074726, `Art/build/GuardBaton.py`. One mesh, 2.6 studs long, 4,950 triangles. The attachment `Grip` is in the middle of the straight grip; the shaft points to +Y, the side handle to -Z.
- **Sizes (creator):** 1.5 times for the burly guard, whose hand hid the normal one, 1.15 times for the round guard. Coding reads them from the number attribute `PropScale` on `Characters.Guards.Big` and `Round`. After swapping a guard's model, set it again.
- **Raised arm:** the tall guard's hand went 0.09 studs into his ear, with or without a baton. Coding swings every guard's raised arm 10 degrees outward, which clears it.

## Tested

- In Blender, all three guards in the carry, wind-up and strike poses: shaft and side handle go into no hand, arm or body.
- In Play, guards and player held still by script: all three draw the baton, it sits exactly on the hand's grip point at the right size, and the tall guard's raised hand clears his ear. No script errors.
- Not tested when this was written: a real swing that lands, the strike pose and the other two guards' raised arms in Play, and two players. Coding tests the swing next.
