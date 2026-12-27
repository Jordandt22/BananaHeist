# Duffles in the place

The big duffle replaces the small loot bag, full and empty. The creator approved both ("Approve both duffles"); they are uploaded and in the place, saved as version 137. The rules are in [[2026-12-26 205 Duffle B2 and lobby rules approved]] and [[2026-12-26 206 Empty duffle worn from the start]].

![[Duffle in game 2026-12-26.jpg]]

The hat is the shop's fedora; the glasses and shoe blocks are Coding's stand-ins.

- **In the place:** `ServerStorage.Props.BananaBag` (full, 4.00 x 1.65 x 1.37 studs without the strap) and `ServerStorage.Props.EmptyBag` (3.79 x 1.45 x 0.66). Each has the PrimaryPart `Bag` with the attachment `WornSpot`, and a part `Strap`. No code change.
- **Models:** 73117750196113 (full bag 6,884 triangles, strap 1,036) and 132918556241453 (empty bag 8,026). Mesh and map IDs in `Art/assets.json`, the old small bag under `replaced`.
- **Tested in Play, one player, no script errors:**
    - The empty bag is worn in the lobby and after `/go`. Walking, running, crouching and rolling with both bags.
    - Dropping: the full bag lies on the floor without its strap and the monkey wears the empty one again. Picking up with E held.
    - Knocked down with a full bag: it drops, and the body lies on the empty one. `/up` puts everything back in place.
    - Through the front door with the full bag and the gun out, and into the van: the bag is counted and the van gets ready to drive off.
- **Small faults, left as they are:** a roll dips the bag into the floor for about 0.1 seconds. A lying body presses a corner of the empty bag 0.4 to 0.7 studs into the floor, not visible from the camera. The first full bag is plain grey for a few seconds while its textures load; Coding was told that preloading would hide it.
- **Measured, not walked:** on the way from the vault to the front door the ends of the full bag brush door frames, panelling, the counter gap and the office's topiary where the route hugs a corner. The bag has no collision, so nobody gets stuck.
- **Not tested:** two players, four riders in the van, the van's drive to the end, a phone.
