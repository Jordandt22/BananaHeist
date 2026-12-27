# Version 3 screens in the game

UI Builder put the approved version 3 screens in the place and tested them in Play. Place version **134**. The creator asked for each ("Start reload and roll", "Start earnings while you wait", "Start the shop while you wait", "Start the loading screen while you wait", "start the lobby while you wait") and for each picture upload.

![[desktop-room.jpg]]

- **Ammo, reload and roll:** "6 / 6" with the spare shots, a ring while reloading, a Reload button on phones, the crouch button turns into Roll while you sprint. New item icons from the 3D models.
- **Earnings:** the win panel shows what each earns and what you have; a lost heist says that nothing was earned.
- **Loading screen:** when joining and when changing servers.
- **Shop:** all seven tabs, buying, wearing, taking off, a preview on your own monkey.
- **Lobby:** menu, join with a code, the room, the countdown. **Still switched off** (`RoomConfig.HasLobby`): Coding switches it on after a test with several players. Until then the game starts behind the van and the shop cannot be opened.

**Changed from the drawings after seeing them in the game:** phone shop cards are 8 px taller and a long name takes two lines ("Banana bazooka" was cut off); the bank's card is 12 px wider on phones; the menu or room is hidden while the shop is open, because it shone through.

**Checked in Play, alone:** computer, iPhone 14, iPhone 7, iPad and an emulated controller; Play, Private room, a wrong code, Cancel, Leave, Ready up to the start of the heist; buying a bow tie; with the lobby switched off. 36 checks of the words pass.

**Not checked:** a real phone, two or more players in a room, the public game, sending an invite, a slow connection. In the menu the shop preview shows only the item's icon: there is no monkey there yet.

**Not in the game yet:** the bazooka slot and crosshair. They are drafted and go in with Coding's bazooka.
