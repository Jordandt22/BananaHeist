# Banana bags and the getaway van

The creator said "Build bag and van" on 2026-12-25, so a heist can now be won. Adds to [[2026-12-25 25 Guards knock players down]].

## How it works (rules chosen by Coding unless noted)

- Hold the button at the banana pile in the vault to fill a bag. One bag per player at a time, carried on the back. Carrying a bag is suspicious (creator, earlier).
- Knocked down, or resetting your character: the bag drops beside you and anyone can pick it up. A bag lost off the map goes back to the vault.
- Walking up to the van loads your bag.
- With at least one bag loaded and everyone who is up at the van, a countdown runs and then the heist is won. Walking away cancels it. Players who are down can be left behind.
- Carrying does not slow you down yet.
- After a win or a loss the heist starts over by itself (placeholder until there is a lobby), with a full vault.
- Helping up is now on F (Y on a controller), so it does not clash with picking up a bag on E (X).

## Starting numbers (chosen by Coding, not tuned or approved)

| Number | Value | Config |
|---|---|---|
| Bags in the vault | 4 | `BagConfig` |
| Filling a bag | 3 s | `BagConfig` |
| Picking up a dropped bag | 0.5 s | `BagConfig` |
| Reach | 8 studs | `BagConfig` |
| Countdown at the van | 5 s | `HeistConfig` |

## Placeholders

- A yellow block as the bag, and Map Building's yellow block as the pile.
- Plain text for the goal, the countdown, winning and losing.
- The vault stands open; the keycard and the drill are not built.

## Tested in Play

- Solo: filled a bag, loaded the van, cancelled the countdown by walking off, won, clean restart. Bag dropped on a character reset, picked up again, and returned to the vault after falling off the map.
- Two simulated players: a guard caught the carrier in the lobby; the teammate helped them up and took the bag; the van waited for a teammate who was up; won together; won with a teammate left behind.
- The monkey as a temporary player character: runs, fills a bag, carries it and gets knocked down. The stand-in bag goes into its head and tail (3D Modeling 1 measured what fits).

## Not tested

- Three or four players, a phone or controller, and a whole heist played by hand (players were moved by script between places).
- How the buttons look: they work and are switched on, but do not appear in Studio's screenshots.
