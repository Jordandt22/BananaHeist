# Everyone plays as the monkey

The creator said "Yes, use the monkey" on 2026-12-25. Every player is now the monkey from [[2026-12-25 28 Monkey in the place]], instead of their own Roblox avatar.

- When the server starts, `PlayerModelService` copies `ServerStorage.Characters.Monkey` to where Roblox looks for the player character. There is one stored model, so replacing it changes everyone.
- If the model is missing, players keep their own avatars and the server prints a warning.

## Tested in Play

- With the keyboard, carrying a bag: jumps 7.3 studs, climbs a 20-stud ladder and lands from the top.
- Comes back as the monkey after dying and after a restarted heist.
- Two simulated players: carrying the bag, knocked down (with the test command), helped up, the teammate takes the bag, won together. Each player sees the other's bag and tipped tail.

## Not tested

- Holding a tool or weapon, more than two players, a phone or controller.

## Seen

- The test windows printed "No asset content representation found" for two texture files, 94411889689062 (the round guard's texture pack) and 70575566979635 (not in `Art/assets.json`, probably the monkey's). The monkeys still looked right.
- All players look the same; there is nothing yet to tell teammates apart except the name above the head.
