# Coding handoff (2026-12-26)

The first Coding handoff. Module map, attributes, remotes, tags and test commands: [[Technical Architecture]]. This note holds only what is not there.

## Where things stand

- **Version 3 is being built**, in this order (Coding's choice): playtest fixes, reload and roll, saved data and earnings, random guard routes, shop logic, lobby (rooms, codes, teleport), ragdoll, breakable pieces and glass, bazooka. The creator moved saved data and earnings forward.
- **Newest:** [[2026-12-26 236 Breaking and the bazooka built]]: the last two parts of version 3. It says what is not tested.
- **Before that:** [[2026-12-26 226 Shop, lobby server side, falls and sprint switch built]] says what is built and what is not checked. The lobby is switched on (`RoomConfig.HasLobby`, [[2026-12-26 242 Lobby switched on]]), but not yet tested with real people.
- **Up to random guard routes** ([[2026-12-26 184 Playtest fixes, reload, roll and earnings built]] and [[2026-12-26 189 Saved money works, random guard routes built]] say what was tested). An independent review of saves, reload and roll was done and its findings are fixed.
- Studio may use the data stores now; the creator turned that on.
- Nothing since `cc1aac3` is committed; the creator has not asked for it. StyLua and Selene are clean.

## Next steps

1. Bazooka model: in the place since version 148 and checked ([[2026-12-26 244 Banana bazooka checked in the game]]). Nothing left to do unless the creator wants the pose different.
2. The tube stays level when aiming up or down. If the creator wants it to tilt, tilt head and tube together.
3. The lobby screens are there ([[2026-12-26 226 Shop, lobby server side, falls and sprint switch built]] and entry 227): rooms work with two simulated players ([[2026-12-26 240 Two players tested in a room]]). The limit is 4 and `HasLobby` is on ([[2026-12-26 242 Lobby switched on]]). Next: the creator publishes and tries it with a friend.

## Not tested by anyone

- A real phone, and 3 or 4 real players. A third player was only used for joining and leaving in the lobby.
- A real controller; only Studio's emulator, for ready and the peel.
- Guards that walk while aiming the real gun. The extra guards at 3 stars together with the vision cones.
- Saved money on a real server.
- The lobby in the public game: finding a room, codes and invites with real people.
- Leaving and coming back during a heist, which should give no new rockets.
- A bullet or baton missing someone who rolls. How the scream sounds.
- Knocking out the tourist and the chef with two players. Alone it works: three hits, they lie flat, and they are up again for the next heist.

The lobby after a won heist, which other notes still list as open, was tested alone with the real ready screen and works.

## Coding's choices, not creator decisions

Say so when you mention them. Most are marked in [[Core Gameplay]] and in the comments of the Config files.

- Controls: Left Shift to sprint, C to crouch, 2 or R1 for the peel.
- 3 hits for a guard or customer, 1 second between shots, 2 seconds to reload, on R.
- Guard routes: one at random per heist; the same one can come up twice in a row.
- Bazooka: blast radius, range, that it leaves players unharmed and the manager standing, that windows do not glow.
- Roll: crouch while sprinting; its speed, time and stamina; that it dodges hits.
- Customers: how far and how fast they notice a gun, and how far a scream carries.
- Someone whose save cannot be opened plays without saving, instead of being kicked.
- Drill: anyone can use it; heat and restart times.
- Vision cones: shown within 60 studs; 36 studs long and how faint they are now. The creator asked for a little smaller and fainter.
- Peel: how near counts as stepping on it.
- Lobby: leaving the ring takes your ready back. While gathering, players may walk around, guards ignore them, nothing can be taken and nobody gets hurt. The spot is a 14 stud square, so its corners reach a little outside the painted ring.

## Known, left alone

- A model from `ServerStorage` can be plain grey for a moment the first time a player sees it. **`PreloadAsync` is no fix:** Roblox's docs say it does nothing for `SurfaceAppearance`. Polish.
- Crouching players float 0.12 studs above the road. Lowering them is worse: while crouch-walking the feet already dip up to 0.39 into the floor, the full duffle reaches 0.07 to 0.10 into it, and the head would no longer match what guards see (`MovementConfig.CrouchDrop`).
- With the bazooka in a crouch, the right forearm is close to the top of the shop's boots ([[2026-12-26 255 Arms stay off the feet when crouch-walking]]).
- `PreSimulation` handlers do not run in the order they were connected: `CrouchPoseController` ran after `DrillController` although it connects first. So it needs to know which hands are in use (`hasEmptyHand`).
- Crouching customers' arms can touch, because the hiding spots are 3.0 studs apart (Map Building; entry 156).

## Open questions

Closed: only the bazooka breaks queue posts and crates, as built ([[2026-12-26 238 Only the bazooka breaks posts and crates]]). **Do not ask about changing the baton swing pose:** it was asked, and the creator answered that everything else looks good.

## Traps

**Files**

- **Rojo is live.** Every save in `Game/` goes straight into Studio, and into the next place save, whoever makes it. While someone else tests or saves, write in your scratchpad and copy it in on your turn.
- The running `rojo serve` (since 17:09 on 2026-12-26) was not started by Coding. It hangs under the Claude app, so it stops when the app closes. If no Rojo is running, start `rojo serve` in `Game/` and check that Studio is connected.
- `default.project.json` has a new path, `ReplicatedFirst.Loading` (`src/first`). A `rojo serve` from before that does not sync it: restart Rojo once, or changes in `src/first` never reach Studio.
- In Git Bash `cp` asks before overwriting and then skips the file; use `command cp -f` after checking the target. Run StyLua and Selene from `Game/`.
- Coding does not save the place. Ask the next session in the Studio queue, and get the version number from them. `game.PlaceVersion` in Edit is not the saved version.

**Testing in Play**

- **The game starts in the menu.** Type `/private` for a room, then `/go`, or guards ignore you and nothing can be taken. Leave more than 1 second between two chat commands, or one gets lost.
- Guards act between your tool calls. Anchor their `HumanoidRootPart`, or start a watcher with `task.spawn` first. To let one go: `Anchored = false`, then `SetNetworkOwner(nil)`.
- Alone, going down loses the heist, and about 6 seconds later the crew gathers again.
- With the gun out the monkey faces the camera. Put it away before testing something "behind the player".
- When a shot or a peel seems to miss, check walls and the queue ropes first. Guards walk around the ropes (z about 26), and the front wall is at about z 38.
- `SendAsync` for a chat command never returns when called from `execute_luau`: put it in `task.spawn`.
- Entering a room in Studio switches servers and runs the last saved copy of the place. To test a room with unsaved changes, let `ServerKind.find` return "Room" for one test and put it back.
- `require` from `execute_luau` gives your own copy of a module, not the running one. For specs and Config use `:Clone()`.
- The bank's floor is at y 1. The lobby is x -46 to 46, z 12 to 38; players appear at about (34, 2.3, 68).

- Phones: in Edit `StudioDeviceSimulatorService:SetDeviceAsync("iphone_14")`, `StopSimulationAsync()` afterwards. On it `user_mouse_input` wants the middle of a button's `AbsolutePosition` plus 47 in x, and nothing added in y.
- To shoot someone who walks, from a script: keep the monkey 7 studs behind them every frame and fire `BananaGunShot` from the client.
- The drill's `StandBack` decides the slopes Map Building put at the vault door: tell them before changing it.

**Two players**

- In Edit: `task.spawn(function() game:GetService("StudioTestService"):ExecuteMultiplayerTestAsync(2, "Name") end)`. It takes 105 to 150 seconds. The new windows are listed as not responsive but answer; the one that fails on Client is the server.
- `AddPlayers(1)` on the server's `StudioTestService` adds one within about a minute. End with `EndTest("Success!")` on the server.

**Camera and characters**

- A new heist gives everyone a new character. Anything that takes the camera must point `CameraSubject` at the new one when it lets go (`VanController`, entry 153).
