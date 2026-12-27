# Technical architecture

Owned by Coding. What exists in `Game/src` and how it fits together. The server decides everything; clients only show it.

## Built

Status 2026-12-25: guard patrols, spotting, chasing, searching, knocking down, banana bags and the van are built and playtested in the bank blockout ([[2026-12-25 09 Guard patrols and spotting built]], [[2026-12-25 14 Guards chase and search]], [[2026-12-25 25 Guards knock players down]], [[2026-12-25 32 Banana bags and the getaway van]]). Knocking down, helping up, bags and escaping are tested with two simulated players. Not tested with more, or on a phone. Built since then: see the change log; the newest is [[2026-12-26 184 Playtest fixes, reload, roll and earnings built]] and [[2026-12-26 189 Saved money works, random guard routes built]].

| Module | Does |
|---|---|
| `shared/Config/DetectionConfig` | Sight range and angle, warning fill and drain times |
| `shared/Config/VisionConeConfig` | The vision cones: how near a guard must be, colours, how see-through |
| `shared/Config/GuardConfig` | Guard speeds, pauses, chase and search |
| `shared/Config/HealthConfig` | Health of players, guards and customers, and after being helped up |
| `shared/Config/GuardWeaponConfig` | The guards' baton and gun |
| `shared/Config/CivilianConfig` | How customers stroll, how fast they run and hide, how they see a gun and how far a scream carries |
| `shared/Config/InjuryConfig` | Helping up: hold time, reach, safe time after |
| `shared/Config/BagConfig` | Bags in the vault, fill and pick-up times, reach |
| `shared/Config/KeycardConfig` | Stealing, dropping and using the keycard |
| `shared/Config/ManagerConfig` | How the manager wanders |
| `shared/Config/VaultConfig` | How long the vault door and its wheel take to open |
| `shared/Config/DrillConfig` | The drill: drilling, starting and restarting times, heat, noise, where the player stands |
| `shared/DrillRules` | Heat and when cooling works, the same for client and server (spec: `Game/tests/DrillRules.spec.luau`) |
| `shared/Config/PeelConfig` | Banana peels: how many, how long a guard is down, where they land, how near is stepping on one |
| `shared/Config/BandanaConfig` | The bandana colours |
| `shared/Config/MovementConfig` | Walking, sprinting, stamina, crouching and rolling |
| `shared/Config/MoneyConfig` | The money's name and sign, the pay per bag, the most anyone can have |
| `shared/Money` | Writes an amount: $1,500. Use it everywhere (spec: `Game/tests/Money.spec.luau`) |
| `shared/Config/GunConfig` | The banana gun: damage, magazines, reloading, times, distances, how forgiving a shot is |
| `shared/Config/BazookaConfig` | The bazooka: rockets, blast, range, times. Its stars are in `StarConfig` |
| `shared/Config/BreakConfig` | How many chunks fly, how fast and how long |
| `shared/Chunks` | How a broken part is divided into chunks (spec: `Game/tests/Chunks.spec.luau`) |
| `shared/Aim` | Where a shot goes and what it hits, the same for client and server (spec: `Game/tests/Aim.spec.luau`) |
| `shared/MovementRules` | Stamina, speed and roll rules (spec: `Game/tests/MovementRules.spec.luau`) |
| `shared/Config/ShopConfig` | Everything the shop sells: names, slots, prices. `SELLS_GUN_SKINS` is off until version 5 |
| `shared/Cosmetics`, `shared/CosmeticStandIns` | Puts worn items on a character or gun; plain models until the real ones are there |
| `shared/Config/RoomConfig` | The lobby: on or off (`HasLobby`), room size, codes |
| `shared/Config/RagdollConfig` | How someone falls over |
| `shared/Config/HeistConfig` | Countdown before a heist (5 seconds) and at the van, time from the end of a heist until the crew gathers again |
| `shared/Config/VanConfig` | How the van drives off, and where the camera watches from |
| `shared/Config/StarConfig` | Highest star level, stars for being spotted and for a shot, seconds until the next one, and at how many extra guards come |
| `shared/Detection` | Sight cone, meter and zone maths (spec: `Game/tests/Detection.spec.luau`) |
| `server/Services/GuardService` | One guard per patrol route: patrols, watches, raises the first star, chases and searches; keeps guards' health. At 3 stars it adds the extra guards, until the next heist |
| `server/Services/Sight` | Who can be seen by guards and customers, and what blocks it: people and glass do not. What hits and searches reach: glass does block that |
| `server/Services/GuardAttack` | How a chasing guard attacks: baton with a wind-up, gun from 2 stars, and which one is in its hand |
| `server/Services/Bullets` | Bullets in flight: whom they hit |
| `server/Services/CivilianService` | One customer per route: strolls, screams at a drawn gun (1 star, nearby guards come), runs to a crouching spot at the first star, can be knocked out |
| `server/Services/CivilianRules` | Who hides where (spec: `Game/tests/CivilianRules.spec.luau`) |
| `server/Services/Stroll` | Walking a route with pauses, for customers and the manager |
| `server/Services/CombatRules` | Health, reach and weapon choice (spec: `Game/tests/CombatRules.spec.luau`) |
| `server/Services/GuardBrain` | The rules for what a guard does next (spec: `Game/tests/GuardBrain.spec.luau`) |
| `server/Services/GuardWalker` | Walks a guard to a place, around walls |
| `server/Services/GuardAnimator` | Walk and run animations (standard R15 clips) |
| `server/Services/InjuryService` | Players' health; knocks them down and lets teammates help them up |
| `server/Services/InjuryRules` | Who can help whom, and when everyone is down (spec: `Game/tests/InjuryRules.spec.luau`) |
| `server/Services/BagService` | Bags: filled, carried, dropped, picked up, loaded in the van |
| `server/Services/HeistService` | Whether the crew is gathering or the heist is on, won or lost; the countdowns; the van; resets everything after a heist |
| `server/Services/LobbyService` | Who stands in the gathering spot and who is ready. Clients ask through the remote `SetReady` |
| `server/Services/VanService` | Who is in or beside the van; holds the riders still while it leaves |
| `server/Services/HeistRules` | When the crew can start and drive off (spec: `Game/tests/HeistRules.spec.luau`) |
| `server/Services/KeycardService` | The keycard: on the manager, stolen, dropped, used at the reader |
| `server/Services/ManagerService` | The manager wandering his office, and standing still with his hands up |
| `server/Services/GunService` | Gives everyone the banana gun and decides what a shot or a threat does |
| `server/Services/BazookaService` | The bazooka of who bought it: rockets, the shot and what its blast does |
| `server/Services/BreakService` | Breaks Models tagged `Breakable` and puts them back for a new heist. Broken ones wait in `ServerStorage.BrokenThings` |
| `server/Weapons` | What gun and bazooka share: giving them, where shots start, how often one may shoot |
| `server/Services/MagazineRules` | What a reload moves (spec: `Game/tests/MagazineRules.spec.luau`) |
| `server/Services/MoneyService` | Banana Bucks: pays the crew when the van gets away, adds and takes money |
| `server/Save/SaveService` | The only code that uses the data store: opens, keeps and closes every player's save. Read with `get`, change with `change` |
| `server/Save/Profile` | One save: opening, writing, closing; only one server at a time may write it (spec: `Game/tests/Profile.spec.luau`) |
| `server/Save/SaveRules` | What is in a save, its version and migrations, what cannot be stored (spec: `Game/tests/SaveRules.spec.luau`) |
| `server/Services/ShopService` | Buying and wearing items. Clients ask through `BuyItem` and `WearItem` |
| `server/Services/ShopRules` | Who can buy or wear what (spec: `Game/tests/ShopRules.spec.luau`) |
| `server/Rooms/ServerKind` | Whether this server is the menu or a room (a reserved server of the same place) |
| `server/Rooms/MenuService` | The menu: sends players to an open room, a new one or the one of a code. No monkeys there |
| `server/Rooms/RoomService` | A room: its code, its leader, keeping it on the list, leaving |
| `server/Rooms/RoomDirectory` | The list of rooms all servers share (MemoryStore) |
| `server/Rooms/RoomRules` | Codes and which open room to pick (spec: `Game/tests/RoomRules.spec.luau`) |
| `server/Rooms/Travel` | Sends players to another server and tries again |
| `server/Services/VaultService` | The vault door: swings or slides open, shuts for a new heist |
| `server/Services/DrillService` | The drill on the vault door: who drills, progress, heat, noise |
| `server/Services/PeelService` | Banana peels: counts them, puts them on the floor, lets the first guard who steps on one slip. Clients ask through the remote `DropPeel` |
| `server/Services/MovementService` | Keeps stamina and crouching, sets the speed, allows rolls. Clients ask through the remotes `MoveIntent` and `Roll` |
| `server/Services/PlayerModelService` | Makes everyone play as the monkey |
| `server/Services/BandanaService` | Gives each player their own bandana colour |
| `server/Services/BandanaRules` | Which colour is free (spec: `Game/tests/BandanaRules.spec.luau`) |
| `server/Characters` | Small lookups for player characters |
| `server/Bodies` | Laying someone on the floor and standing them up. Customers and the manager walk through each other and through guards; guards bump into each other. Players bump into each other, except into whoever is drilling |
| `server/Ragdoll` | The loose fall: joints without strength, moved by the server, held still once at rest |
| `server/Pickups` | What bags and the keycard share: buttons, reach, wearing and dropping |
| `server/Held` | Puts a prop in someone's hand: guards' weapons and the drill |
| `server/Npcs` | What guards, customers and the manager share: routes, stand-in bodies |
| `server/NavigationZone` | One invisible zone over the map, so a change of floor material does not send guards on detours |
| `server/Services/SuspicionService` | Whether a player is suspicious, and why |
| `server/Services/StarService` | The star level; only goes up during a heist |
| `server/Services/StarRules` | When it goes up (spec: `Game/tests/StarRules.spec.luau`) |
| `server/Dev/` | Studio-only test area and chat commands |
| `client/Controllers/GuardIndicatorController` | Placeholder "?" and "!" above guards and customers |
| `client/Controllers/ScreamController` | Stand-in sound for a customer who screams |
| `client/Controllers/VisionConeController` | The filled light on the floor that shows what nearby guards see. Same numbers and sight lines as the server; shorter while you crouch |
| `client/Controllers/KeycardPromptController` | Shows the keycard buttons only when they would work |
| `client/Controllers/MovementController` | The sprint and crouch keys (Input Action System); on a touch screen sprint is a tap switch; crouch while sprinting rolls |
| `client/Controllers/RollPoseController` | Stand-in pose for everyone who rolls |
| `client/Controllers/CrouchPoseController` | Stand-in crouch pose for every player, and the arms: empty, with a weapon or with the drill |
| `client/Controllers/CivilianPoseController` | Stand-in pose for scared customers: crouched, hands on their head, trembling |
| `client/CrouchPose` | The crouch that both use |
| `client/BazookaPose` | How the arm holds the bazooka on the shoulder; `CrouchPoseController` uses it |
| `client/BreakGlow` | The orange glow on what the bazooka is aimed at |
| `client/Controllers/BreakController` | The flying chunks and the sounds of breaking |
| `client/Ui` | Everything on screen during a heist, the phone buttons and the drawing of the action prompts ([[Base UI Built]]). Reads attributes only; the words are in `HeistText` (spec: `Game/tests/HeistText.spec.luau`) |
| `client/Controllers/VanController` | Shows the van driving off with its riders, and the camera for it |
| `client/Controllers/ShiftLockController` | Moves shift lock to Alt |
| `client/Controllers/GunController` | Aiming and firing your own gun or bazooka: camera, mouse, crosshair, and the actions `Aim` (1, L1, the toolbar and a phone button), `HoldAim` (right mouse button), `Reload` (R, D-pad down; no button drawn yet) and `Shoot` (phone button) |
| `client/Controllers/JumpController` | The action behind our own phone jump button; hides Roblox's once a button is bound to it |
| `client/GunCrosshair`, `client/BazookaCrosshair`, `client/GunEffects` | Crosshairs; the rocket and its explosion, the yellow ball and the guards' bullets, and stand-in sounds |
| `client/Controllers/HandsUpController` | The manager's hands-up pose |
| `client/Controllers/GuardAttackController` | Stand-in poses for the baton, its wind-up and the gun; shows the bullets |
| `client/Controllers/DrillController` | Stand-in pose, spinning bit, sparks, smoke, glow and sounds of the drill; shows the driller the cool button in time |
| `client/Controllers/PeelController` | Drops a peel (2, R1, or a button on its action); stand-in sounds for landing and slipping |
| `client/Controllers/DownCameraController` | The camera follows your head while you are down |
| `client/Invite` | Inviting friends to your room |
| `client/Controllers/ReadyController` | Ready, or not after all (E, X, or a button on its action) |
| `client/Controllers/GuardFeetController` | Less bobbing for short-legged guards, so their feet sink less |
| `client/JointPose` | Changes a pose on top of the animation that is playing |
| `client/Controllers/DevHudController` | Studio-only text line for testing |

## What the map provides

- **Patrol route:** a Folder tagged `GuardPatrol` with invisible anchored parts named 1, 2, 3... One guard walks them in order and loops, around anything in the way. Folders inside it with numbered parts of their own are other routes for the same guard, who takes a random one every heist and starts at its part 1.
- **Extra guards:** a Folder tagged `GuardArrival`, built the same way. At 3 stars one guard comes in at each part, one after the other, goes to where the nearest player was, and then shares a patrol route.
- **First look at a model:** a weapon or prop from `ServerStorage` can be plain grey for a moment the first time a player sees it, while its textures load. `ContentProvider:PreloadAsync` does not load `SurfaceAppearance` textures, so that is no fix. Left for polish.
- **Guards with big hands:** the number attribute `PropScale` on a model in `ServerStorage.Characters.Guards` makes its weapons that much larger (1 without it).
- **Customers:** a Folder tagged `CivilianRoute` per customer, built like a patrol route. With a single part someone stands there.
- **Breakables:** a Model tagged `Breakable`, and `Glass` as well if it is glass. The tags go on the Model, not its parts. Shots break only glass; a blast breaks everything. `BazookaOnly` as well makes it glow when a bazooka is aimed at it. A Breakable inside another one breaks along with it. Keep them anchored. The attribute `ChunkColor` (Color3) on the Model sets the color of its chunks, for a model with a picture on it.
- **Crouching spots:** one Folder tagged `CowerSpots`; each part faces where the person looks. With too few spots the rest crouch where they are.
- **Staff-only area:** an invisible part tagged `SuspiciousZone`, with CanCollide, CanQuery and CanTouch off and a text attribute `ZoneName`.
- **Banana pile:** a visible anchored part tagged `BananaPile`; the fill button sits on it. More than one is fine, they share the vault's bags.
- **Van area:** an invisible part tagged `GetawayVan` around the van, with CanCollide, CanQuery and CanTouch off. Bags are handed in there.
- **Gathering spot:** an invisible part tagged `GatherSpot` that fills the space the crew stands in to get ready. Players should appear inside it. Without one, anywhere counts.
- **Van:** a model tagged `VanModel`, nose along its look direction, with an invisible part `Bay` that fills the space to stand in. It drives 80 studs forward, so keep the road free. Without the tag, standing in the van area counts as being in the van and nothing drives. Doors and wheels are optional; their names are in `VanController`.

- **Vault door:** a solid anchored part or model tagged `VaultDoor`. It slides along its own X axis by its width. Without one the vault stands open. A model with the attribute `SwingDegrees` (-180 for the round door) turns about its pivot instead, so the pivot stands upright on the hinge; a part named `Wheel` directly under it spins first. People and guards pass through a door that moves, and it turns solid once nobody stands in it.
- **Card reader:** a part tagged `KeycardReader` on the hall side of the wall. The code colours it red or green.
- **Drill spot:** an invisible part tagged `DrillSpot` on the hall side of the vault door, where the bit goes in, front face toward the hall, with CanCollide, CanQuery and CanTouch off. Not inside the door model, so it stays put when the door opens. Without one there is no drill.
- **Manager's route:** a Folder tagged `ManagerRoute`, built like a patrol route. Without one there is no manager and no keycard, so never place a door without a route.

## What the server publishes

| Where | Attribute | Values |
|---|---|---|
| Workspace | `Stars` | 0 to 3 |
| Workspace | `HeistState` | Menu (this server is the lobby menu), Gathering (before a heist: guards ignore everyone, nothing can be taken and nobody gets hurt), Playing, Leaving (the van drives off, about 4 seconds), Won, Lost |
| Workspace | `RoomCode`, `RoomOpen`, `RoomLeader` | the code (empty without one), whether anyone may be sent here, user id of who was here first |
| Workspace | `LeftAt` | server time the van left, until the next heist |
| Workspace | `BagsInVault`, `BagsInVan` | counts |
| Workspace | `VaultOpen` | true or false |
| Workspace | `KeycardPlace` | Nowhere, Manager, Player, Floor, Used |
| Workspace | `DrillState` | Idle, Drilling, Overheated (waiting to be restarted), Done |
| Workspace | `DrillProgress` | 0 to 1; stays when the drill stops |
| Workspace | `DrillUserId` | who is drilling (user id), or empty |
| Workspace | `DrillColdAt` | server time the drill was last cold, or empty. Heat for a bar: `DrillRules.getHeat(now - DrillColdAt, DrillConfig)`; yellow from `DrillConfig.CoolFrom`, red from `OverheatAt` |
| Workspace | `KeycardHolder` | display name, or empty |
| Workspace | `HeistSeconds` | how long a won heist took, or empty |
| Workspace | `StartAt` | server time the heist starts, only during that countdown |
| Workspace | `EscapeAt` | server time the van drives off, only during the countdown |
| Models tagged `Guard` | `Warning` | 0 to 1 |
| Models tagged `Guard` | `WarningUserId` | the player the warning is about, or empty when it only heard something |
| Models tagged `Guard` | `GuardState` | Patrol, Suspicious, Chase, Search, Down (until the next heist, or for a moment after a slip) |
| Models tagged `Guard` | `Slipped` | true while Down from a banana peel, or empty |
| Models tagged `Guard` | `Health` | 0 to 100 (`HealthConfig.GuardHealth`) |
| Models tagged `Guard` | `Weapon` | what is in its hand: Baton, Gun, or empty |
| Models tagged `Guard` | `SwingAt` | server time the baton lands, only during the wind-up |
| Models tagged `Civilian` | `CivilianState` | Calm, Running, Cowering, Down (until the next heist) |
| Models tagged `Civilian` | `Warning` | 0 to 1, while it sees a drawn gun |
| Models tagged `Civilian` | `Screaming` | true for a moment, or empty |
| Models tagged `Civilian` | `Health` | 0 to 100 (`HealthConfig.CivilianHealth`) |
| Model tagged `Manager` | `HandsUp` | true, or empty |
| Player | `SuspiciousReason` | text, or empty |
| Player | `Health` | 0 to 100 (`HealthConfig.PlayerHealth`); 0 while down |
| Player | `Down` | true, or empty |
| Player | `BulletHitAt` | server time a bullet last hit; changes with every hit |
| Player | `Ammo` | shots in the gun (`GunConfig.MagazineSize` at the start) |
| Player | `SpareAmmo` | shots that are left to reload |
| Player | `ReloadedAt` | server time the reload is done, only during one (it takes `GunConfig.ReloadSeconds`) |
| Player | `RolledAt` | server time of the last roll |
| Player | `SaveState` | Loading, Ready, or Off (this visit is not saved) |
| Player | `Money` | Banana Bucks; empty while loading and when nothing is saved |
| Player | `Earned` | what the won heist paid, until the crew gathers again, or empty |
| Player | `Item_<Id>` | Owned, Worn, or empty: a shop item |
| Player | `EnteringRoom` | true while the menu looks for a room, or empty |
| Player | `RoomProblem` | NotFound, Full, Failed, or empty |
| Player | `Travelling` | Room or Menu while on the way to another server, or empty |
| Player | `Sprinting` | only on your own client: true while sprinting |
| Player | `Peels` | banana peels left (`PeelConfig.PeelsPerHeist` at the start) |
| Player | `AtGatherSpot` | true in the gathering spot, only while gathering |
| Player | `Ready` | true when ready; ends on leaving the spot |
| Player | `HelpedBy`, `HelpStartedAt` | who is helping this player up (user id) and since when (server time), or empty |
| Player | `AtVan` | true while in or beside the van, or empty |
| Player | `InVan` | true while standing in the van, or empty |
| Player | `CarryingBag` | true, or empty |
| Player | `HasKeycard` | true, or empty |
| Player | `Drilling` | true, or empty |
| Player | `Stamina` | 0 (empty) to 1 (full) |
| Player | `Winded` | true after running empty, until recovered |
| Player | `Crouching` | true or false |
| Player | `BandanaColor` | a colour |
| Player | `HoldingWeapon` | true while the banana gun or the bazooka is in the hand, or empty |
| Player | `Rockets` | rockets left (`BazookaConfig.Rockets` at the start), or empty without a bazooka |
| Player | `InHand` | only on your own client: Gun, Bazooka, or empty |

## Remotes

The server creates them and checks everything that comes in.

| Remote | Direction | Carries |
|---|---|---|
| `MoveIntent` | client to server | wanting to sprint or crouch |
| `Roll` | client to server | wanting to roll (no arguments) |
| `ReloadGun` | client to server | wanting to reload (no arguments) |
| `DropPeel` | client to server | wanting to drop a banana peel behind you (no arguments) |
| `SetReady` | client to server | true for ready, false to take it back; only counts in the gathering spot |
| `BuyItem` | client to server | the item's id |
| `WearItem` | client to server | the item's id, true to wear it or false to take it off |
| `EnterRoom` | client to server | "Play", "Private", or "Code" and the code; only in the menu |
| `LeaveRoom` | client to server | back to the menu (no arguments); only in a room, between heists |
| `BananaGunShot` | both ways | the point aimed at; back to everyone: who shot and where it ended |
| `BazookaShot` | both ways | the point aimed at; back to everyone: who shot, where the rocket starts and where it ends |
| `Broken` | server to clients | the biggest parts of what broke, and the place that pushed them away |
| `GuardShot` | server to clients | which guard shot, where the bullet starts and where it would end |
| `BananaGunAim` (unreliable) | client to server | the point aimed at, while the manager is in the crosshair |

## Swapping in the real guard

Put rigged models in the folder `ServerStorage.Characters.Guards` (one per body shape, any name), each with a Humanoid, `HumanoidRootPart` and `Head`. Each route gets a random one, instead of the plain dummy, with no code change. Up to about 5 studs wide and 6 tall (the burly guard). Paths are planned for a body 5.5 wide (`AgentRadius` in `GuardWalker`), so keep doorways and gaps at 8 studs or more. Walk and run animations come from `GuardAnimator`. Set the attribute `WideArms` to true on a model whose hands go into its body when it walks: it then gets the older clips.

## Swapping in the real customers

Put rigged models in the folder `ServerStorage.Characters.Customers`, built like the guards, with the standard R15 part names. The customers take them in turn, instead of the plain coloured dummies, with no code change. A model with a long stiff coat needs the number attribute `CrouchDrop`: how many studs its hips may sink when it crouches. It then leans from the waist only.

## The player character

Everyone plays as `ServerStorage.Characters.Monkey` ([[2026-12-25 42 Everyone plays as the monkey]]). To change it, replace that model and keep its name; it needs a Humanoid, `HumanoidRootPart`, the standard R15 part names and `BodyBackAttachment`. Do not add a `StarterCharacter` by hand: the server makes it.

## Swapping in the real bag

Put a Model with a PrimaryPart at `ServerStorage.Props.BananaBag`. It sits against `BodyBackAttachment` on the upper torso, instead of the yellow block, with no code change. Keep it within 1.8 wide, 0.7 high and 1.3 deep, with the PrimaryPart as large as the whole bag: that is what fits between the monkey's head and tail. The code tips the bone `Tail1` down the whole game.

For a bag worn slung across the back, give the PrimaryPart an Attachment `WornSpot`: it goes on `BodyBackAttachment`, turned the same way. Put the empty bag at `ServerStorage.Props.EmptyBag` with the same `WornSpot`; everyone without a full bag wears it. Without that model nobody wears an empty one.

## Swapping in the real manager and keycard

`ServerStorage.Characters.Manager` (like a guard model) and `ServerStorage.Props.Keycard` (a Model with a PrimaryPart) replace the stand-ins, with no code change. The card sits against `BodyBackAttachment` on the manager's upper torso.

## Swapping in the real banana gun

Put a Tool with a part named `Handle` at `ServerStorage.Props.BananaGun`. It replaces the yellow block, with no code change. An Attachment `Muzzle` in the handle, looking forward, is where shots are seen to start; without one that is the middle of the handle.

## Swapping in the real bazooka

Put a Tool with the parts `Handle` and `Rocket`, welded together, at `ServerStorage.Props.BananaBazooka`. It replaces the yellow tube, with no code change. An Attachment `Muzzle` in the handle, looking forward, is where the rocket is seen to start. The code hides `Rocket` while none is loaded and lets a copy of it fly.

## Swapping in the real baton and guard gun

Put a Model with a PrimaryPart at `ServerStorage.Props.GuardBaton` and `ServerStorage.Props.GuardGun`. They replace the plain blocks, with no code change. An Attachment `Grip` in the PrimaryPart goes in the hand, as with a Tool: with the arm stretched forward its look direction points ahead and its up direction points up. So a gun's barrel runs along the look direction, and a baton stands along the up direction. Blocks now: baton 0.3 x 2.4 x 0.3, held 0.3 above its lower end; gun 0.4 x 0.5 x 1.6.

## Swapping in the real banana peel

Put a Model with a PrimaryPart at `ServerStorage.Props.BananaPeel`. It replaces the yellow cross, with no code change. Make the PrimaryPart as high as the whole peel, pivot in the middle, up along +Y; about 2.2 studs wide.

## Testing in Studio

Type in chat while playing: `/go` (start the heist without getting ready), `/arena` (go to the test area), `/weapon` (take the banana gun out, or put it away), `/ammo` (all shots back), `/rocket` (all rockets back), `/blast` (break everything within 8 studs), `/whole` (everything whole again), `/money` ($500 more), `/peel` (all peels back), `/bag` (get a bag from nowhere, or drop yours), `/card` (get the keycard, or drop it), `/drill` (the vault door drilled to 90%), `/hurt` (lose as much health as one bullet takes), `/down` (knock yourself down), `/up` (get up), `/newsave` (start over: no money, no items); with `HasLobby` on also `/play`, `/private`, `/join CODE` and `/leave`, `/star` (one star more), `/calm` (stars, guards and customers back to the start).

Changing servers works in a playtest. The server you arrive on runs a saved copy of the place, up to some minutes old. Unsaved changes are not in it.

Saving works in Studio only with "Enable Studio Access to API Services" on (Game Settings, Security). Studio has its own store, `PlayerSaves_Studio`, so tests never touch real progress. Without the setting everyone plays with `SaveState` Off and has no money.
