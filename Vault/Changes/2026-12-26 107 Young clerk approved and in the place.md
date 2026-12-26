# Young clerk approved and in the place

The creator approved the young clerk's look. He is stored as `ServerStorage.Characters.Clerk`, next to the teller and the manager, saved as version 74. He does not appear in the bank yet: no code places him, and where he stands is to be agreed with Map Building.

- Model 75009228913853, `Art/build/Clerk.py`. 5.63 studs tall, 21,322 triangles, HipHeight 1.86, collision Box, no scripts. Attachment points: hat, both grips, both shoulders, back.
- **No `WideArms`:** he uses the newer walk and run clips. Both sets tested in Play, with the game's own animation and foot code (he had the `Guard` tag in the test), at 7 and 14 studs per second. Height of his lower foot over the floor, in studs:

| Clips | Walk | Run |
|---|---|---|
| Newer (chosen) | -0.09 to 0.07 | -0.16 to 0.32 |
| Older (`WideArms`) | -0.29 to 0.66 | -0.28 to 0.69 |

- Looked at 8 moments of each of the four clips, front and side: no holes or tearing.
- Hands: in the newer walk the palms pass close in front of the thighs and brush the trousers. A rough measure with simplified shapes says up to 0.2 studs deep; in close-ups it does not stand out. In the older clips the hands stay clear, but the feet are worse.
