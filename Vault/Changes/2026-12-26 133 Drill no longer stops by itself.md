# Drill no longer stops by itself

UI Builder saw the drill stop half a second after a teammate restarted it ([[2026-12-26 132 Drill panel on screen]]). Coding reproduced it: with one player on the drilling spot, it stopped in 5 of 5 tries. The two monkeys pushed each other off the spot, which counted as walking away.

- **Now:** other players pass through whoever is drilling, so nobody can push them off. When the drilling ends, players bump into each other as before.
- Tested with two players: 5 of 5 tries keep drilling, walking into the driller does not move them, and after going down at the drill and being helped up everything is normal again.
