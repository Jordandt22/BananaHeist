# Loot bag in the place, vault door and frame stored

Saved on 2026-12-25 as place version 59.

- **Loot bag:** `ServerStorage.Props.BananaBag`, the approved duffle ([[2026-12-25 80 Loot bag model approved]]). The game uses it instead of the yellow block; no code changed. Seen in Play: it sits on the running monkey's back clear of the head, bandana and tail, with the pocket facing out, and lies flat on the floor with its "Pick up" button after a drop.
- **Bank manager:** `UpperTorso` now has a `BodyBackAttachment`, so the keycard sits right on his jacket instead of 0.25 studs off it. Seen in Play: his arms stay clear of the jacket while he walks.
- **Vault door and frame:** `ServerStorage.Props.VaultDoor` and `VaultFrame` ([[2026-12-25 55 Vault door model approved]]), stored standing where they belong in the bank, so a copy only needs a parent. The door has `SwingDegrees` = -180 and no `VaultDoor` tag yet. Map Building puts them in the bank; until then the grey stand-in still slides.
  - Checked in Edit: rays pass through the frame's opening, the shut door fills it, and the open door ends beside it against the vault wall.
  - Not tested: a player walking through the real frame, and the game's swing code on the real door.

**Two things learned:** Roblox's importer turns every GLB half round, so a prop with a front needs a half turn in its pivot. A mesh's `CollisionFidelity` only sticks when it is set after the part is in the place; `Art/kit/rig15_place.luau` now does that. The guards, monkey and manager still have Roblox's default collision.

**The bank teller is not in the place.** With the game's walk her knee came through the front of her stiff skirt. The skirt gets new joints first ([[2026-12-25 84 Bank teller model approved]]).
