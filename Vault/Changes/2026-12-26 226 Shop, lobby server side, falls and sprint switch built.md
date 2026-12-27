# Shop, lobby server side, falls and sprint switch built

Coding built these parts of [[version_3_plan]] and tested them in Play. The creator asked for them ("Build the shop", "yes, make sprint a tap switch on phones", "start on the lobby", "start on the ragdoll").

![[Ragdoll guard down 2026-12-26.jpg]]

- **Shop:** buying, wearing and saving the items of [[2026-12-26 174 Shop cosmetics list]]. Models are plain stand-ins; the shop screen is UI Builder's.
- **Sprint on phones:** a tap switches it on, another tap off; the button lights up. So a thumb is free to roll.
- **Lobby, server side:** Play, private rooms, codes, leaving, and staying together after a heist. **Switched off** (`RoomConfig.HasLobby`) until the lobby screens are there; until then the game starts behind the van as before.
- **Falls:** everyone falls over loosely, away from the hit; on a peel the feet shoot out. The body lies still after about a second, and gets up where there is room. While you are down the camera follows your head.
- **Bigger monkey:** the drill, crouch and van fit 4.8 studs. In the van the riders pass through each other.
- **Duffle:** the code wears an empty one from the start and swaps it for a full one ([[2026-12-26 206 Empty duffle worn from the start]]); the models are not in the place yet.

**Checked in Play, alone:** buying with too little money, nonsense requests, items kept in the next playtest; the switch, walking and rolling on a simulated iPhone 14; a player, both guards and a customer falling and getting up or reset; handing in a bag, driving off, drilling; a wrong and a full code, Play, Private, joining by code, leaving, no leaving during a heist, a heist and back in the same room. 149 checks of the rules pass. An independent review of the lobby and one of the falls were done and their findings fixed.

**Not checked:** two or more players in one room, the public game, a real phone, helping a teammate up after a loose fall, falling right next to a wall, the empty duffle.

**Correction:** changing servers does work in a Studio playtest, unlike what earlier notes say. The new server runs a saved copy of the place that can be some minutes old.

**For the creator, when the lobby goes live:** the place allows 60 players; a room needs 4.
