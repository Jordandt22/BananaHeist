# Drill panel on screen

The creator said "Build the panel". The approved drill panel ([[Version 2 UI Mockups]]) is in the game and works with Coding's drill ([[2026-12-26 129 Drill built]]). Place version 96. Pictures and details: [[Base UI Built]].

- **While you drill:** a panel above the toolbar with the percentage, twelve progress blocks and the heat bar.
- **Cool it now:** the edge turns yellow. On touch the action button gets a snowflake and "Cool it!".
- **Overheated:** the panel turns red and says "Restart the drill"; the heat bar runs back while the button is held.
- On a computer and controller the button is shown in the panel, not beside the player.
- The objective line says "Drill the vault door open" once drilling has started, unless you or a teammate holds the keycard.

**My choices, not asked:** only the driller sees the panel while it runs; once it has overheated, everyone close enough to restart it does. "The vault door is open" stays for 3 seconds. On a small phone the panel is narrower and its title is "Drilling", to stay clear of the sprint button.

**Tested in Play:** desktop, small phone, notched phone, tablet, controller, and two players (one drills, the other restarts). No script errors, and the panel overlaps nothing. Text spec 18 of 18. The guards were moved out of the way for these tests, and `/drill` was used to reach the end. **Not tested:** a real phone.

**Seen once, for Coding:** with two players, the teammate restarted the drill while the first driller was still on the standing spot, and the drill stopped by itself after half a second. A second try, with the first driller standing slightly to the side, kept drilling. Probably the two push each other off the spot; not proven.
