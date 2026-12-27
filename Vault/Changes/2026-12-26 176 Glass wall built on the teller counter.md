# Glass wall built on the teller counter

The look chosen in [[2026-12-26 166 Long glass wall chosen for the teller counter]] is in the place, saved as version 117. The creator still has to say yes to how it looks in the game.

![[Glass wall 2026-12-26.jpg]]

**New pieces**, all in `Workspace.Bank.TellerArea.GlassWall` (Model):

- `Frame` (Model): `Post_1` to `Post_6`, `PostFoot_1` to `PostFoot_6`, `Beam`, `BeamLine`, and three slots of two `SlotSide` and one `SlotTop`. It stays when the glass breaks.
- `Pane_1` to `Pane_5` (Models): one `Glass` part and two `Shine` strips each. Tagged `Breakable` and `Glass`, the marking Coding proposed; no code uses the tags yet.

**Not breakable yet:** the panes have no collisions, so shots, sight and players pass as before. A solid pane always blocks sight and shots, so Coding's breaking code has to make them solid.

**Checked in Play:** no ray is blocked by the wall and there are no console errors. With the panes made solid for a test, a monkey could still jump over the wall from the counter's front edge.
