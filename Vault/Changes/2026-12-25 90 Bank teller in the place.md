# Bank teller in the place

The bank teller is stored as `ServerStorage.Characters.Teller`, saved as version 63. She does not appear in the bank yet: no code places her.

- Model 102785112746196 with her lowered hips ([[2026-12-25 87 Teller's hips lowered, new upload]]). HipHeight 1.05, collision Box, no scripts, same attachment points as the bank manager.
- `WideArms` is on, so she uses the older walk and run clips. Tested both sets at 8 moments of each clip, from the front and the side:
  - Older clips: nothing comes through the skirt, and her hands stay at least 0.27 studs away from it.
  - Newer clips: her knees stay inside too, but in the walk a hand goes about 0.14 studs into the skirt.
- Walked at 7 and ran at 14 studs per second on level ground in Play, with the game's own animation and foot code. Her lowest foot goes from 0.38 studs under the floor to 0.28 above it, on average 0.07 under.

**For Coding:** `GuardFeetController` corrects the feet only of characters with the `Guard` tag. In the test she got that tag; without it her feet sink up to 0.44 studs.

## Leg angles of Roblox's clips, in degrees

For the next characters. Front is plus; "knee" is how far it bends.

| Clip | Thigh | Knee up to |
|---|---|---|
| Walk 507777826 (`WideArms`) | -61 to 103 | 123 |
| Run 507767714 (`WideArms`) | -55 to 99 | 132 |
| Walk 913402848 | -12 to 53 | 93 |
| Run 913376220 | -19 to 71 | 144 |
