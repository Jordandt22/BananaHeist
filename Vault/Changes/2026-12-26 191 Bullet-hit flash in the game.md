# Bullet-hit flash in the game

The approved red flash ([[2026-12-26 178 Bullet-hit flash approved]]) is built and in the place, version 121 (saved, not published). It uses Coding's signal `BulletHitAt` ([[2026-12-26 184 Playtest fixes, reload, roll and earnings built]]).

- **As drawn:** one picture over the whole screen, notch edges included, above the game view and under every HUD piece and guard tag. Full at once, gone after half a second; a new hit while it fades goes back to full.
- **Numbers:** `shared/Config/HitFlashConfig`: `FadeSeconds` 0.5 and `Strength` 1 (1 is as drawn). Starting values.
- **Picture:** `Art/ui/hit-flash.png`, a smaller white copy of UI Designer's drawing that the game tints with the HUD's danger red. Uploaded with the creator's yes, Image 133949976434460.

**Tested in Play, no script errors:** computer, small phone, notched phone and tablet (simulated). A real guard's bullet flashes the screen and the baton does not. The bullet that knocks you down flashes too (tested with `/hurt`). Going back to the lobby after a lost heist does not flash.

**Not tested:** a real phone; a controller (the flash does not depend on the controls); two players at once.

Pictures: [[Base UI Built]]. In them the flash is held at full strength.
