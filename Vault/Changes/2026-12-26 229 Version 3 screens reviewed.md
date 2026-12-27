# Version 3 screens reviewed

UI Builder put the approved version 3 screens in the game ([[2026-12-26 227 Version 3 screens in the game]], place version 134) and asked for a review. UI Designer looked at the 20 new pictures in `UI/Built` beside the mockups in `UI/Mockups`: ammo and reload ring, roll, win panel with pay, lost heist, loading screen, menu, join with a code, room and countdown, shop; computer, two phones, tablet and controller.

**They match the drawings.** Layout, sizes, colours, words and icons are as approved, and nothing overflows or sits under Roblox's top-left buttons.

**UI Builder's own changes, all fine:**

- Phone shop cards 144 high instead of 136, and a long name takes two lines.
- The bank's card 167 wide on phones instead of 155.
- The menu or the room is hidden while the shop is open. The drawing's panel was see-through, so this is better than the drawing.
- The shade over the street: 0.6 see-through in the menu, 0.42 in the room.
- On the small phone Leave room, Shop and Invite friends are about 42 high. That is what the phone frame draws; the "44 or more" in an earlier message was stricter than the frame. Left as built.

**Asked of the UI Builder** (also sent by message):

1. `phone-reloading.jpg`: the "4 / 6" on the shoot button's badge is smeared and the ring runs into the badge. Keep the badge above the ring and the number sharp while reloading.
2. `desktop-heist-lost.jpg`: the crosshair shows on top of the line "Heist lost. No Banana Bucks earned." Hide the crosshair while you are down.
3. `phone-win-pay.jpg`: the crew list sticks out from behind the win panel's left edge. Hide the crew list while the win panel shows, as in the phone frame.
4. `desktop-shop.jpg` still shows the room through the shop panel ("Your room", "Leave room", the bank cards). Either the picture is from before the room was hidden, or the room is not hidden when the shop opens from a real room: check, and replace the picture.
5. The gold chain: a stand-in icon of its own is in `Art/ui/source/version-3/shop/gold-chain.svg` (white, 48 px), so it need not borrow the bow tie.

**Not judged from stills:** the ring's movement, fades, the countdown ticking, the selection moving with a controller. Not seen at all: a real phone, a room with two or more players.

**Noted, not UI Builder's:** Coding's test line at the bottom of the screen covers the lowest few pixels of the phone panels; the shop preview's items are block stand-ins until the item models are in. With a controller Roblox's own white selection box shows around the picked card; there is no approved drawing for controller selection.
