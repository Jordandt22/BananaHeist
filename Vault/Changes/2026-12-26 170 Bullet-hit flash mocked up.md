# Bullet-hit flash mocked up

The first of the version 3 mockups. Ideas & Docs asked for it by message after the creator started version 3 ([[2026-12-26 169 Version 3 started, playtest fixes first]]). The creator's playtest note: "Getting hit by a bullet should make the screen flash red in the corners" ([[2026-12-26 168 Version 2 playtest notes]]).

**Drawn and waiting for the creator's approval. Nothing is sent to UI Builder yet.**

- Three new frames in the Figma file, in a new row under the lobby frames: computer `39:2`, phone `39:146`, and a states strip `39:325`. Pictures in `UI/Mockups/` (`version-3-hit-flash-desktop.png`, `-phone.png`, `-states.png`).
- A soft red glow in each of the four screen corners, in the HUD's danger red, strongest at the very corner. The middle of the screen and the middle of each edge stay clear, so aiming is not covered.
- It sits over the game view and under every HUD piece, so the bars and text stay readable.
- Example timing: full red at once, fading over about half a second; a new hit while it fades goes back to full. The numbers are examples and belong in a Config module.
- The HUD pieces are unchanged from the approved frames `23:3` and `23:6`.

**Open:** the creator's approval of the look. Whether a baton hit flashes too is not decided (the creator's note names bullets).

The note is [[Version 3 UI Mockups]]; [[Base UI Plan]] points to it.
