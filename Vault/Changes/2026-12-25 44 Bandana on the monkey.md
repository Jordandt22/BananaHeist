# Bandana on the monkey

The creator approved the look from [[2026-12-25 43 Players get coloured bandanas]] ("Approve the bandana", 2026-12-25). It is on `ServerStorage.Characters.Monkey` in the place Banana Heist, version 29, so every player wears it.

- **Still open:** everyone's bandana is blue until the code gives each player a colour (Coding).
- `Monkey.Bandana` is one MeshPart, welded to `Head`, no collision, no mass. Its SurfaceAppearance's `Color` is the tint; set on the server, the player's own screen showed the change.
- **Tints for Roblox:** blue `#1f66f0`, yellow `#ffb81e`, green `#1fb86a`, pink `#ff7a90`. Yellow and pink differ from the approved picture's values on purpose: in Roblox's light those turned greenish and lilac.
- **Colour-blind players:** measured from Studio pictures, green and pink are the closest pair for the most common kind (green-blind), different but not strongly.
- Tested in Play with one player: walking, jumping, carrying the small bag; it stays put and clears the bag. Not tested: several players with different colours, lying down when knocked down.
- Model 105759085970513, 2,328 triangles, one 512 texture set; IDs in `Art/assets.json`.
