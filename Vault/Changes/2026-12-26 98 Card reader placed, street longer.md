# Card reader placed, street longer

The card reader the creator approved replaces the red block, and the street is ready for the getaway drive Coding is building. Saved as version 70.

![[Card reader 2026-12-26.jpg]]
![[Getaway street 2026-12-26.jpg]]

- **Reader:** `BankMarkers.KeycardReader` is now 3D Modeling 2's model, pivot (-11.5, 3.5, -17.5), front to +Z. The tag `KeycardReader` is on its part `Lens`, the lamp; `Casing` and `Lens` stay without collision. The red block is in `ServerStorage.Retired.VaultSquareOpening`.
- **Van:** `Bank.Street.GetawayVan` has the new tag `VanModel`, asked for by Coding. The invisible area keeps its own tag `GetawayVan`.
- **Street:** road, sidewalks and curbs now run to x 200 (before: 140, where the driving van would have ended on the grass). Two more buildings on the far side, three across the end (`EndBuilding_1` to `_3`), a sidewalk and trees. The grass now reaches 500 studs each way.
- **Keep free for the drive:** the road at z 54 to 64 up to x 150, and the camera spot around (39, 7, 69).

Checked: nothing in the van's way from x 66 to 150. In Play, with the guards removed after seeing them patrol, the card at the new reader opened the vault and the lamp went from red to green; no console errors. The drive itself is not tested here, Coding does that.
