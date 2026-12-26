# Getaway van and drill in the place

Both approved models are in the place, saved as version 61: `ServerStorage.Props.GetawayVan` ([[2026-12-25 81 Getaway van model approved]]) and `ServerStorage.Props.Drill` ([[2026-12-25 83 Cordless drill model approved]]). Neither is used in the game yet: Map Building parks the van, and the drill waits until the creator starts it with Coding.

**Van**

- Textures, colours, the stripe across the door lines and the direction are right in Studio.
- Players can stand in the cargo bay. In a playtest four monkeys walked up the invisible ramp and stood inside, two in front and two behind each other. Sprinting in and out works, and the walls hold from inside and outside.
- Players can't jump inside: Roblox skips the jump under a ceiling that low.
- The rear doors start open and have no collision. The part `Bay` fills the space to stand in, for the code.

**Drill:** the orange is as bright as in the approved picture. The dull colour was only the preview.

**Guards:** `CollisionFidelity` of the tall, round and burly guard is now `Box`; the earlier setting never took, because it was made before the parts were in the place. All three walked the whole staff round in Play without getting stuck.
