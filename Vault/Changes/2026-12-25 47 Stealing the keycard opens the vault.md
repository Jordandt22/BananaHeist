# Stealing the keycard opens the vault

The creator said "Build the keycard" on 2026-12-25. This is the quiet way into the vault from [[Map Plan]]. The drill, the loud way, is not built.

**Not playable yet:** the code is in the game, but the vault door, the card reader and the manager's route are not in the map. Until the door is placed, the vault stands open as before.

## How it works (rules chosen by Coding unless noted)

- The bank manager carries the keycard (creator, [[Characters]]). He wanders his office with the card on his back.
- Hold the button behind him to steal it. In front of him or beside him there is no button.
- The holder uses the card at the reader by the vault. The door slides open and stays open for the rest of the heist; the card is used up.
- Knocked down, or resetting your character: the card drops beside you and anyone can pick it up. Lost off the map, or its holder leaves the game: it goes back to the manager.
- Holding the card is not suspicious. Being in the office is, as before.
- A new heist shuts the vault and gives the card back to the manager.
- The goal line on screen says what to do next, and who has the card.

## Starting numbers (chosen by Coding, not tuned or approved)

| Number | Value | Config |
|---|---|---|
| Stealing | 1.5 s, within 6 studs | `KeycardConfig` |
| Counts as behind | up to 70 degrees either side of straight behind | `KeycardConfig` |
| Using the reader | 1 s | `KeycardConfig` |
| Picking up a dropped card | 0.5 s | `KeycardConfig` |
| Manager | walks at 6, waits 4 s at each point | `ManagerConfig` |
| Door | opens in 2 s | `VaultConfig` |

## Placeholders

- A plain dummy in a plum suit as the manager, a gold block as the card.
- The manager does not notice players. That comes with the civilians.

## Also changed

- Bags can no longer be filled through the back wall of the bank.

## Tested in Play, with a temporary door, reader and route

- Solo: no button in front of the manager, letting go early gives nothing, stealing, the reader with and without the card, walking into the vault, filling a bag, winning, clean restart, dropping and picking up the card.
- Two simulated players: the holder is knocked down, the teammate helps them up, takes the card and opens the vault; the holder leaves the game.
- Guards still patrol and catch.

## Not tested

- The real door, reader and route, because they are not placed. More than two players, a phone or controller. Players were moved by script, so nobody has sneaked up on the manager by hand.
