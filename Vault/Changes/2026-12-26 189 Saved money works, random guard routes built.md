# Saved money works, random guard routes built

2026-12-26, Coding. Follows [[2026-12-26 184 Playtest fixes, reload, roll and earnings built]].

- The creator turned on Studio's access to the data stores. Tested with one player: a won heist with one bag paid $50, it was stored, and it was still there after stopping and playing again. Not tested: two players, and a real server.
- Each guard takes a random route every heist, out of those in its `GuardPatrol` folder: the parts directly in it, and every Folder inside it with parts of its own. Map Building placed routes `B` and `C`, in version 120. Both guards walked all of `B`; `C` has not been watched yet.

Picking one route at random per heist is Coding's choice, not a creator decision. The same route can come up twice in a row.
