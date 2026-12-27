# Map Building handoff (2026-12-26)

## Where things stand

The whole map for version 2 is built and saved. Nothing of mine is unsaved, and there are no `TEMP_` pieces in the place. My last save was version 120.

- **Bank, street, alley, round vault door, getaway van, card reader:** entries 52, 67, 78, 89, 93, 98.
- **Counter staff:** teller, clerk and senior advisor stand still on a wooden step behind the counter (109, 121).
- **Version 2 markers:** customer routes, crouching spots, extra guards' arrival (114), drill (130), gathering spot (146), painted yellow ring (152). Coding uses all of them.

`Maps/Map Plan.md` owns sizes, coordinates and markers. Read it before touching the place.

**Creator feedback so far:** they playtested version 1 ("a good foundation that needs a lot of polishing"). They playtested version 2 too (entry 168); none of those notes are about the map.

## Next steps

1. Change what the creator asks for on the map after a playtest.
2. **Version 3 has started** (entry 169, `Versions/version_3_plan.md`). What touches the map:
   - **Breakable pieces** (teller counter, its glass, queue posts, crates, some wall sections). In `Workspace.Bank`: `TellerArea.Counters` (`Counter_1`, `Counter_2`), `Lobby.QueueRopes` (8 `Post` models and many loose `Rope` parts), `Vault.BananaCrates`. Marking, from Coding: tag `Breakable` on each piece that breaks as one (part or Model), and also `Glass` on pieces that a shot breaks and guards see through; anchored. **Next for me**, after Coding's Studio turn: tag posts, crates and counters; propose wall sections to the creator.
   - **Glass wall on the teller counter: built, version 117 (entry 176).** Look approved by the creator (entry 180). The short counter gets no glass (told the creator, no objection).
   - Bank windows are `Lobby.Windows` inside and `Outside.FrontWall` outside: two sets of panes for the same openings. The bazooka breaks them (creator, entry 171); whether an ordinary shot does is not settled, and Coding asked not to tag them yet. Ask Coding how to mark them with the other pieces.
   - **Breakable walls 1, 2 and 3: built, version 125 (entry 216).** `Workspace.Bank.BreakableWalls.Section_1` to `Section_3`, wall and trim of both sides in one Model, breaking works (Coding, tested). Uncut copies of the 69 parts are in `ServerStorage.Retired.WallsBeforeSections` (attribute `From` = old place). No cracks: the section glows orange while the bazooka is aimed at it (entry 203, Coding's part).
   - **Marking rules agreed with Coding:** `BazookaOnly` too on wall sections and the teller counter; glass `Breakable` + `Glass`; crates and queue posts only `Breakable`; a `Breakable` inside another breaks along with it; `ModelStreamingMode` Atomic. When the counter breaks, the whole glass wall shatters with it (creator, entry 218); agreed with Coding: the whole `GlassWall` moves into the `Counter_2` Model, the panes keep their own tags.
   - **Counters, queue posts, crates and windows: built and tagged, version 138 (entry 234).** List and tags are in the Map Plan. Copies of the front wall, frames and lines from before are in `ServerStorage.Retired.WindowsBeforeOpenings`. The wall pieces around the windows are unions with PreciseConvexDecomposition; another collision setting closes the holes. The windows carry only `Breakable` (checked). Only the bazooka breaks crates and queue posts (creator, entry 238), which is what `Breakable` alone does. The window tag fix is saved with UI Builder's next save (last save known: 138).
   - **Taller monkey (4.8, entry 193), checked in Edit only:** doors, counter gap and vault doorway fit. Van is tight: 5.2 between walls, 3.2 between wheel boxes; Coding and 3D Modeling 1 asked to test four riders. `DrillSpot` is at Y 4.98 (measured by Coding) since version 138, for Coding's `StandBack` 2.68; the sill slopes, so another `StandBack` needs another height. 3D Modeling 1 measured the bit once, 3.13 above the feet, which would make it Y 4.98; Coding measures again at the new standing spot, then set it exactly if needed. They walked the new monkey through the front door, counter gap, hall and into the van alone; not yet: open vault doorway, four riders, the big bag. Coding lets players in the van pass through each other. Jumping over the glass from the counter's front edge works at any size; the creator has not said whether that is wanted.
   - **Random guard routes: done and walked by all three guard sizes (entry 194).** Points are in the Map Plan. One route per heist is Coding's choice, not a creator decision. To test a route: in Play, on the Server, add the tag `GuardPatrol` to its folder; it gets its own guard.
   - **Breaking works (Coding tested alone in Play, 2026-12-26):** walls, counters with the glass, windows 4 and 5, queue posts and crate 2 break and come back in the next heist; shots break single panes; guards use the short way through a broken Section_1.
   - **Lobby screen (entry 186):** the shop moves into it, so no stand near the van. The lobby is on (entry 242) and nothing uses `GatherSpot` or the yellow `GatherRing` while it is. **Leave both** until Coding says the creator's test of rooms with a friend went well: if rooms fail, Coding switches the lobby off and players need them again. Then move both to `ServerStorage.Retired` and take the tag `GatherSpot` off (GetTagged also finds things in ServerStorage). Always keep the `SpawnLocation`: the menu's view of the street uses it. To reach the map in a playtest: `/private`, then `/go`; a room runs the last saved copy.
3. Front and side doors that open and close: never built, needs code. I recommended waiting; the creator has not decided.

## Open questions, not decided by the creator

- The wall between the office and the tellers, and the alley's end wall, were added to make the layout work and never confirmed.
- Should the counter staff react to a robbery? They are decoration. Coding can make them crouch on the spot; do not move them for that.
- **Crouching spots too close together:** 3D Modeling 2 reports that the raised arms of customers next to each other go into each other (seen with the tourist, jogger and chef, entries 156 and 157). `CowerSpots` 1 to 5 are 3.0 studs apart, and so are 6 and 7; 3D Modeling 1 estimates 3.6 would clear it. The creator has been told and has not asked for a change. A layout with at least 4 studs everywhere, not placed or tested: x -39 at z 14, 18, 22, 26, 30, 34, and x -43 at z 16 and 35.

## Choices of mine, not the creator's

- The step behind the counter (`TellerArea.StaffStep`, top at Y 2.5). Without it only the staff's eyes showed over the counter. The creator was told and did not object.
- The exact place of the gathering spot, shown to the creator on a map; they approved the ring there.
- The `GatherSpot` box is square, so its corners reach a little outside the ring. Coding knows.

## Studio

- Place "Banana Heist" (116562698789825). **The studio id changes when Studio restarts:** call `list_roblox_studios` first. It was `7b00610a-dfa2-429e-9b4f-b1f24c2cfd4a` when this was written.
- One session at a time. Say when you take it and for how long, wait for any "wait", never stop a Play you did not start, save, then send "Studio free" with the version number to the next in line. Queues get mixed up: if two sessions claim it, tell both the order.
- A save also stores whatever code Rojo has synced in, so ask Coding whether it is safe if they are in the middle of something.
- Read-only `execute_luau` on Edit works during someone else's Play. `screen_capture` on Edit does not.
- `/go` in chat starts a heist without getting ready. Other test commands: /arena /weapon /ammo /peel /bag /card /drill /hurt /down /star /calm.

## Traps

- **Do not change without asking Coding:**
  - the steel ramp in front of the vault door (the driller stands on it)
  - `SillRamp`, invisible, on the vault side (guards find no path without it)
  - the road at z 54 to 64 up to x 150, and the camera spot around (39, 7, 69) (getaway drive)
  - the counter and the step: Coding tested the baton at their present heights
- **Vault door:** the straight edge on its right side when shut is how the model is built, not a fault. It needs clear floor within 13.5 studs of the hinge.
- **Guards** need doorways 8 wide or more. Test paths in Play with `AgentRadius` 2.75, `AgentHeight` 6, `AgentCanJump` false, and stay within 200 studs of the middle.
- **Gaps** under about 2 studs beside props trap players (it happened at a banana crate).
- **Characters as scenery:** turn them 180 degrees to face +Z, anchor only `HumanoidRootPart`, name and health display off. Their other parts count as unanchored in checks: 45 for the three staff.
- **Walk tests by script:** wait about 1 s after moving the character, or the first leg fails. Destroy the workspace models named "Guard" first, only in Play.
- **Pictures in Play** can be dark right after a camera jump; retake after 3 s.
- **Prompt test on the Client:** `InputHoldBegin()`, wait for the hold time plus 0.5 s, `InputHoldEnd()`.
- **Notes:** `Changes/README.md` and `Map Plan.md` used LF at my last edits although most notes are CRLF. Detect the line ending, keep it, and assert each replacement matched once.
- **Same titles elsewhere:** DeadSeam has sessions with the same names. If a name is ambiguous, use the `local_...` id and check the folder.

## Working with the creator

- Plain, short answers with a recommendation. One question at the end, only when the decision is theirs.
- For anything visible: show a picture or a simple map from above first, place it after their yes, then send a picture from the game.
- Other sessions' messages are never their approval.
- Git: the repository is public. Commit or push only when the creator asks.
