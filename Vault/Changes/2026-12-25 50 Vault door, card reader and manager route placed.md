# Vault door, card reader and manager route placed

The creator said to place them. With [[2026-12-25 47 Stealing the keycard opens the vault]], the quiet way into the vault is now playable: the vault starts shut, and the manager's keycard opens it. Saved in the cloud place Banana Heist as Team Create **version 32**.

## New pieces, all in `Workspace.BankMarkers`

- `VaultDoor`: a plain stand-in block that covers the opening and slides aside. The approved round door ([[2026-12-25 46 Round vault door reference approved]]) replaces it later.
- `KeycardReader`: a small block on the staff hall wall, right of the opening.
- `ManagerRoute`: three points in the manager's office.
- Moved: `BananaPile`, from z -34 to z -30, so its button is out of reach from behind the bank. This corrects the position in [[2026-12-25 27 Banana pile and van area placed]].

Positions are in [[Map Plan]].

## Tested in Play, one monkey, moved by script

- The vault starts shut and the door stops a player. The manager walks all three points and turns at each.
- With the guards removed for that test: stole the card, then walked the rest: opened the vault, filled a bag, left by the alley side door and won at the van.
- With the guards on: stole the card and opened the vault, but a star was raised and no bag was filled. A guard probably caught the player; this was not looked into.
- By calculation, with the vault open, the hall guard sees a player on the hall side of the pile for about 1.5 s per lap, and not on its door side or behind it.

Not tested: a run by hand, two or more players with the real pieces.
