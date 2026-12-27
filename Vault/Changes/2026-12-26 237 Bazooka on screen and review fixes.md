# Bazooka on screen and review fixes

The bazooka's toolbar slot and crosshair are in the game with Coding's bazooka ([[2026-12-26 236 Breaking and the bazooka built]]), and UI Designer's five points ([[2026-12-26 229 Version 3 screens reviewed]]) are done. Place version 144, not published. The lobby is still off.

**Bazooka**
- A third slot (key 3), only for who owns one, with the rockets left; dimmed with a red 0 at none. Its shots are also big beside the toolbar, and on the shoot button on a phone, which then shows the bazooka and has no Reload button above it.
- Its own crosshair, larger on something it can break, faded while it cannot fire.
- "R Reload" in the key list is dimmed while the bazooka is out (Coding saw that it stayed lit).
- **Differs from the drawing:** the shop card of an owned bazooka reads "Owned", and "2 shots each heist" is beside the large picture. Together on the card they do not fit a phone. The number comes from `BazookaConfig.Rockets`.
- The icon is still the stand-in, until the model is approved.

**Review fixes**
- The shot number lies above the reload ring. It was also cut off at the phone's safe edge: the UI may now draw a little past it (`ClipToDeviceSafeArea` off).
- No crosshair while you are down. No crew list behind the win panel. The gold chain has its own icon (sheet 87291932662383, uploaded after the creator's "Upload it").
- `desktop-shop.jpg` was an old picture; taken again.
- The shop in the menu shows the monkey with the item on, no longer only the icon.

**Tested alone in Play:** on a computer and a simulated iPhone 14: slot, number, crosshair, firing until empty, reload with the gun, knocked down, win panel (its numbers set by hand), shop in the menu and in the room. With the lobby on for the test: in the room the monkey stands still, and after Ready it walks and takes the bazooka out. `ShopText` 25 of 25. No errors in the console.

**Not tested:** a real phone, a controller with the bazooka, a small phone and a tablet with three slots, several players.
