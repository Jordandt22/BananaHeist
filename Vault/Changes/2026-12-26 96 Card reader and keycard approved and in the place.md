# Card reader and keycard approved and in the place

The creator approved the look of the wall card reader and the gold keycard ("I approve the look"). Both are uploaded (model 131837107245398) and in the place, version 69.

- **Reader:** `ServerStorage.Props.CardReader`, 1.14 wide, 1.7 high, 0.64 deep with the lamp. The lamp is the part `Lens`, which the code colours red or green. Map Building swaps the red stand-in block and puts the tag `KeycardReader` on `Lens`. Neither part collides, or the code's clear-line check would stop at the casing.
- **Keycard:** `ServerStorage.Props.Keycard`, 1 x 0.59 x 0.12. The game uses it from now on instead of the glowing block.

Seen in Play: the card sits firmly on the walking manager's back, chip outside, with its steal button. A dropped card stands on its long edge. Stealing, dropping and opening the vault with it were not played yet; Coding includes that in its next test.

From 20 studs in the lobby's light the card is easy to see on the manager's pink back, though calmer than the glowing block. If players miss it, a `Highlight` is the simplest help.
