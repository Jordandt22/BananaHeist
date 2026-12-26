# Round vault door tested, guards restart on their routes

The round vault door and the parked van ([[2026-12-25 89 Round vault door and van placed]]) work with the guards, the bags and a full heist.

## Changed

At a new heist every guard now goes back to the start of its route. Before, guards stayed where they were, so one that caught you in the vault was shut in there for the next heist. The test command `/calm` also sends them back.

## Tested in Play, one player moved by script

- A full bag carried over the raised edge, in the middle and near both sides.
- The tall, round and burly guard on a test route through the opening: each crossed it four times in 34 seconds.
- The burly guard chasing into the vault, and out of it into the hall.
- A guard who caught the player in the vault: at the new heist he is back in the lobby and walks his route, and the vault is shut.
- The banana gun after the guards' new collision shapes: 9 of 9 standing guards hit, three of each type, about 22 to 33 studs away.
- A full heist with the guards active: card, reader, vault, bag, up the ramp into the van, won in 40 seconds with 3 shots. The new heist starts with the vault shut and the card back on the manager.
- No console errors.

Six tries were played: four times a guard caught the player, once the test stopped just outside the van's area, and the last one was won.

## Not tested

More than one player with the real door, a phone, and a guard following into the van.
