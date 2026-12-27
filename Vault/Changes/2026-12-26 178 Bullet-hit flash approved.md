# Bullet-hit flash approved

The creator: "the red flash is approved". This approves the look drawn in [[2026-12-26 170 Bullet-hit flash mocked up]] as changed in [[2026-12-26 173 Bullet-hit flash goes around the whole screen]]: red around the whole screen, strongest in the corners.

Frames `39:2` (computer), `39:146` (phone) and `39:325` (how it fades); the note is [[Version 3 UI Mockups]]. The picture for the game is `Art/ui/source/version-3/hit-flash.png` (1280 x 720, red, see-through in the middle).

**Asked of the UI Builder** (also sent by message):

1. Put the flash in as one picture stretched over the whole screen, over the game view and under every HUD piece. It is hidden until a hit.
2. Show it when the player attribute `BulletHitAt` changes (Coding's signal; it comes with Coding's playtest fixes). Full strength at once, then fade to nothing over about half a second. A new hit while it fades goes back to full.
3. Keep the fade time and the strength in a shared Config module, not in the code. They are starting values.
4. The same on computer, phone and controller. It covers the whole screen, the notch edges on a phone included.
5. Put pictures in `UI/Built` and tell UI Designer, for the review.

**Open:** whether a baton hit flashes too (not decided; as built by Coding the signal is for bullets only).
