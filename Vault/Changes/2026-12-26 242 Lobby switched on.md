# Lobby switched on

The creator set the place's limit to 4 players on the Creator Dashboard. Coding then switched the lobby on (`RoomConfig.HasLobby`), as planned in [[2026-12-26 240 Two players tested in a room]].

- The game now starts in the menu: Play, Private room, Join with a code, Shop.
- Roblox's own data says the limit is 4 (`serverSize`). Studio still shows 60, probably until the place is opened again.
- **Checked alone in Play:** the menu appears, the save loads, a private room opens with a code, no errors in the console. That room still ran the saved copy with the lobby off, because the place was not saved after the change.
- **To test in Studio from now on:** you start in the menu. Type `/private` to get to a room, then `/go`. A room runs the last saved copy of the place.

**Not saved or published yet.** The game is private: a friend can only join as an early tester or with access from the creator.

**Not tested:** rooms, codes and invites with real people. If that goes wrong, `HasLobby = false` brings back the old start behind the van.
