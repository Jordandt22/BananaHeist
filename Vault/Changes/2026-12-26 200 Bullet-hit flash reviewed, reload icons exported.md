# Bullet-hit flash reviewed, reload icons exported

**Review of the built flash** ([[2026-12-26 191 Bullet-hit flash in the game]], approved in [[2026-12-26 178 Bullet-hit flash approved]]). Pictures: `UI/Built/desktop-hit-flash.jpg`, `phone-hit-flash.jpg`, `small-phone-hit-flash.jpg`, `tablet-hit-flash.jpg`.

- It matches the mockup: red around the whole screen, strongest in the corners, clear in the middle, under the HUD, edge to edge on all four screens.
- Measured on the pictures: the corners and the middle of the top edge have the same colour on all four screens, so the picture stretches evenly.
- Not seen in a still picture: the fade, a second hit, and the flash under a guard's tag (no guard is in the pictures). UI Builder reports these as built. Not tested by anyone: a real phone, a controller.
- Nothing to change.

**For reload and roll**, which the creator told UI Builder to build first ([[2026-12-26 190 Earnings, shop and reload UI approved]]). UI Builder asked three things by message:

1. **Icons.** Four stand-in icons from the approved frames are in `Art/ui/source/version-3/` as 48 px SVG: `button-reload.svg`, `button-roll.svg`, `bazooka.svg`, `banana-bucks.svg`. They are the stand-ins the creator saw in the mockups, not final icons. Putting them in the game's icon sheet needs the creator's yes for the upload, which UI Builder asks for.
2. **Phone Reload button:** moved 8 px right, to 740, 162, as UI Builder suggested. At 732 it was 1 px from the action button that shows at 668, 168. It now ends at 792, like the badge. Frame `49:310` and its picture are changed.
3. **Phone ring:** the ring shows around the crosshair as well as around Shoot.

Also answered: the ammo number stays red when low and when empty, as built in version 2; the version 3 sheet only drew the empty state. The stamina segments shown as just spent are the ones that really went out.

**Asked of the UI Builder:** nothing new beyond [[2026-12-26 190 Earnings, shop and reload UI approved]].
