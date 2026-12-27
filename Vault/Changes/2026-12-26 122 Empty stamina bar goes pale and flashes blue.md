# Empty stamina bar goes pale and flashes blue

UI Designer asked the creator: "Did "approved" mean my suggestion that the empty stamina bar goes pale and flashes blue instead of turning red?" The creator: "yes also for the icons as well".

- **Stamina run empty:** the bar goes pale blue and flashes, instead of turning red. Red now means health ([[2026-12-26 115 Health bar red, stamina bar blue]]). This answers question 15 in [[Base UI Plan]].
- It stays that way until the player can sprint again, which the game already decides (`MovementConfig.RecoverShare`, a quarter of the bar today).
- Drawn on the states sheet in [[Version 2 UI Mockups]] (`version-2-pieces-and-states.png`). New Figma colour `hud-stamina-empty`, #B5D9FF. The bolt icon turns the same pale blue.
- How fast it flashes is not decided. My suggestion is about twice a second; the number belongs in a Config module.
- **Icons:** the creator confirmed the icons are approved as well. Nothing changes from [[2026-12-26 116 Version 2 UI look and icons approved]].

**For UI Builder:** the built stamina bar turns red when run empty ([[Base UI Built]]). Change it to pale, flashing blue when you make the bar blue.
