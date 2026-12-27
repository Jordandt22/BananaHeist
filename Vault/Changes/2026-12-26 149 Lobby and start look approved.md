# Lobby and start look approved

UI Designer showed the creator the five lobby and start frames ([[2026-12-26 147 Lobby and start UI mocked up]]) and asked: "Do you approve the lobby and start look, with the three stand-in icons?" The creator: "Approve it". Pictures and sizes: [[Version 2 UI Mockups]], section "Lobby and start".

**Approved, as drawn:**

- A yellow tick beside each crew name that is ready, or "Not ready" in dim text.
- The ready count under the objective line.
- The "Ready up" prompt on key E above the toolbar, which becomes "You are ready" with "Cancel". On phones the action button grows to 64 px with a tick and "Ready", then a cross and "Cancel".
- The countdown panel in the upper middle.
- The tick, cross and arrow icons, as stand-ins.

**Not decided by this:** the yellow ring and "Crew spot" label on the road. They are in the world and were drawn only as a suggestion; Map Building has asked the creator about a painted ring ([[2026-12-26 146 Gathering spot marker placed]]).

**Rules:** already approved in [[2026-12-26 148 Lobby rules approved]], with a 5 second countdown and the wording as drawn.

**Icons:** four SVG files at 48 px added to `Art/ui/source/version-2/`: `ready-tick` (yellow), `button-ready` (white tick), `button-cancel` (white cross), `spot-arrow` (yellow). Nothing else in that folder was touched.

**For UI Builder:** you can build it. Coding's lobby gives `HeistState` "Gathering", `Ready` per player and `StartAt`; ready is E, and X on a controller.
