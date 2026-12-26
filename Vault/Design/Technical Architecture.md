# Technical architecture

Owned by Coding. What exists in `Game/src` and how it fits together. The server decides everything; clients only show it.

## Built

Status 2026-12-25: guard patrols, spotting, chasing, searching, knocking down, banana bags and the van are built and playtested in the bank blockout ([[2026-12-25 09 Guard patrols and spotting built]], [[2026-12-25 14 Guards chase and search]], [[2026-12-25 25 Guards knock players down]], [[2026-12-25 32 Banana bags and the getaway van]]). Knocking down, helping up, bags and escaping are tested with two simulated players. Not tested with more, or on a phone.

| Module | Does |
|---|---|
| `shared/Config/DetectionConfig` | Sight range and angle, warning fill and drain times |
| `shared/Config/GuardConfig` | Guard speeds, pauses, chase, catch and search |
| `shared/Config/InjuryConfig` | Helping up: hold time, reach, safe time after |
| `shared/Config/BagConfig` | Bags in the vault, fill and pick-up times, reach |
| `shared/Config/KeycardConfig` | Stealing, dropping and using the keycard |
| `shared/Config/ManagerConfig` | How the manager wanders |
| `shared/Config/VaultConfig` | How long the vault door and its wheel take to open |
| `shared/Config/BandanaConfig` | The bandana colours |
| `shared/Config/MovementConfig` | Walking, sprinting, stamina and crouching |
| `shared/Config/GunConfig` | The banana gun: times, distances, how forgiving a shot is |
| `shared/Aim` | Where a shot goes and what it hits, the same for client and server (spec: `Game/tests/Aim.spec.luau`) |
| `shared/MovementRules` | Stamina and speed rules (spec: `Game/tests/MovementRules.spec.luau`) |
| `shared/Config/HeistConfig` | Countdown at the van, time to a fresh start |
| `shared/Config/VanConfig` | How the van drives off, and where the camera watches from |
| `shared/Config/StarConfig` | Highest star level, stars for being spotted and for a shot |
| `shared/Detection` | Sight cone, meter and zone maths (spec: `Game/tests/Detection.spec.luau`) |
| `server/Services/GuardService` | One guard per patrol route: patrols, watches, raises the first star, chases, catches and searches |
| `server/Services/GuardBrain` | The rules for what a guard does next (spec: `Game/tests/GuardBrain.spec.luau`) |
| `server/Services/GuardWalker` | Walks a guard to a place, around walls |
| `server/Services/GuardAnimator` | Walk and run animations (standard R15 clips) |
| `server/Services/InjuryService` | Knocks players down and lets teammates help them up |
| `server/Services/InjuryRules` | Who can help whom, and when everyone is down (spec: `Game/tests/InjuryRules.spec.luau`) |
| `server/Services/BagService` | Bags: filled, carried, dropped, picked up, loaded in the van |
| `server/Services/HeistService` | Whether the heist is on, won or lost; the van; starts it over (placeholder) |
| `server/Services/VanService` | Who is in or beside the van; holds the riders still while it leaves |
| `server/Services/HeistRules` | When the crew can drive off (spec: `Game/tests/HeistRules.spec.luau`) |
| `server/Services/KeycardService` | The keycard: on the manager, stolen, dropped, used at the reader |
| `server/Services/ManagerService` | The manager wandering his office, and standing still with his hands up |
| `server/Services/GunService` | Gives everyone the banana gun and decides what a shot or a threat does |
| `server/Services/VaultService` | The vault door: swings or slides open, shuts for a new heist |
| `server/Services/MovementService` | Keeps stamina and crouching, sets the speed. Clients ask through the remote `MoveIntent` |
| `server/Services/PlayerModelService` | Makes everyone play as the monkey |
| `server/Services/BandanaService` | Gives each player their own bandana colour |
| `server/Services/BandanaRules` | Which colour is free (spec: `Game/tests/BandanaRules.spec.luau`) |
| `server/Characters` | Small lookups for player characters |
| `server/Bodies` | Laying a player or guard on the floor and standing them up |
| `server/Pickups` | What bags and the keycard share: buttons, reach, wearing and dropping |
| `server/Npcs` | What guards and the manager share: routes, stand-in bodies |
| `server/NavigationZone` | One invisible zone over the map, so a change of floor material does not send guards on detours |
| `server/Services/SuspicionService` | Whether a player is suspicious, and why |
| `server/Services/StarService` | The star level; only goes up during a heist |
| `server/Dev/` | Studio-only test area and chat commands |
| `client/Controllers/GuardIndicatorController` | Placeholder "?" and "!" above guards |
| `client/Controllers/KeycardPromptController` | Shows the keycard buttons only when they would work |
| `client/Controllers/MovementController` | The sprint and crouch keys (Input Action System) |
| `client/Controllers/CrouchPoseController` | Stand-in crouch pose for every player |
| `client/Ui` | Everything on screen during a heist, the phone buttons and the drawing of the action prompts ([[Base UI Built]]). Reads attributes only; the words are in `HeistText` (spec: `Game/tests/HeistText.spec.luau`) |
| `client/Controllers/VanController` | Shows the van driving off with its riders, and the camera for it |
| `client/Controllers/ShiftLockController` | Moves shift lock to Alt |
| `client/Controllers/GunController` | Aiming and firing your own gun: camera, mouse, crosshair, and the actions `Aim` (1, L1, the toolbar and a phone button) and `Shoot` (phone button) |
| `client/Controllers/JumpController` | The action behind our own phone jump button; hides Roblox's once a button is bound to it |
| `client/GunCrosshair`, `client/GunEffects` | Crosshair; the yellow ball a shot shows, and stand-in sounds |
| `client/Controllers/HandsUpController` | The manager's hands-up pose |
| `client/Controllers/GuardFeetController` | Less bobbing for short-legged guards, so their feet sink less |
| `client/JointPose` | Changes a pose on top of the animation that is playing |
| `client/Controllers/DevHudController` | Studio-only text line for testing |

## What the map provides

- **Patrol route:** a Folder tagged `GuardPatrol` with invisible anchored parts named 1, 2, 3... One guard walks them in order and loops, around anything in the way.
- **Staff-only area:** an invisible part tagged `SuspiciousZone`, with CanCollide, CanQuery and CanTouch off and a text attribute `ZoneName`.
- **Banana pile:** a visible anchored part tagged `BananaPile`; the fill button sits on it. More than one is fine, they share the vault's bags.
- **Van area:** an invisible part tagged `GetawayVan` around the van, with CanCollide, CanQuery and CanTouch off. Bags are handed in there.
- **Van:** a model tagged `VanModel`, nose along its look direction, with an invisible part `Bay` that fills the space to stand in. It drives 80 studs forward, so keep the road free. Without the tag, standing in the van area counts as being in the van and nothing drives. Doors and wheels are optional; their names are in `VanController`.

- **Vault door:** a solid anchored part or model tagged `VaultDoor`. It slides along its own X axis by its width. Without one the vault stands open. A model with the attribute `SwingDegrees` (-180 for the round door) turns about its pivot instead, so the pivot stands upright on the hinge; a part named `Wheel` directly under it spins first. People and guards pass through a door that moves, and it turns solid once nobody stands in it.
- **Card reader:** a part tagged `KeycardReader` on the hall side of the wall. The code colours it red or green.
- **Manager's route:** a Folder tagged `ManagerRoute`, built like a patrol route. Without one there is no manager and no keycard, so never place a door without a route.

## What the server publishes

| Where | Attribute | Values |
|---|---|---|
| Workspace | `Stars` | 0 to 3 |
| Workspace | `HeistState` | Playing, Leaving (the van drives off, about 4 seconds), Won, Lost |
| Workspace | `LeftAt` | server time the van left, until the next heist |
| Workspace | `BagsInVault`, `BagsInVan` | counts |
| Workspace | `VaultOpen` | true or false |
| Workspace | `KeycardPlace` | Nowhere, Manager, Player, Floor, Used |
| Workspace | `KeycardHolder` | display name, or empty |
| Workspace | `HeistSeconds` | how long a won heist took, or empty |
| Workspace | `EscapeAt` | server time the van drives off, only during the countdown |
| Models tagged `Guard` | `Warning` | 0 to 1 |
| Models tagged `Guard` | `WarningUserId` | the player the warning is about, or empty when it only heard something |
| Models tagged `Guard` | `GuardState` | Patrol, Suspicious, Chase, Search, Down |
| Model tagged `Manager` | `HandsUp` | true, or empty |
| Player | `SuspiciousReason` | text, or empty |
| Player | `Down` | true, or empty |
| Player | `HelpedBy`, `HelpStartedAt` | who is helping this player up (user id) and since when (server time), or empty |
| Player | `AtVan` | true while in or beside the van, or empty |
| Player | `InVan` | true while standing in the van, or empty |
| Player | `CarryingBag` | true, or empty |
| Player | `HasKeycard` | true, or empty |
| Player | `Stamina` | 0 (empty) to 1 (full) |
| Player | `Winded` | true after running empty, until recovered |
| Player | `Crouching` | true or false |
| Player | `BandanaColor` | a colour |
| Player | `HoldingWeapon` | true while the banana gun is in the hand, or empty |

## Remotes

The server creates them and checks everything that comes in.

| Remote | Direction | Carries |
|---|---|---|
| `MoveIntent` | client to server | wanting to sprint or crouch |
| `BananaGunShot` | both ways | the point aimed at; back to everyone: who shot and where it ended |
| `BananaGunAim` (unreliable) | client to server | the point aimed at, while the manager is in the crosshair |

## Swapping in the real guard

Put rigged models in the folder `ServerStorage.Characters.Guards` (one per body shape, any name), each with a Humanoid, `HumanoidRootPart` and `Head`. Each route gets a random one, instead of the plain dummy, with no code change. Up to about 5 studs wide and 6 tall (the burly guard). Paths are planned for a body 5.5 wide (`AgentRadius` in `GuardWalker`), so keep doorways and gaps at 8 studs or more. Walk and run animations come from `GuardAnimator`. Set the attribute `WideArms` to true on a model whose hands go into its body when it walks: it then gets the older clips.

## The player character

Everyone plays as `ServerStorage.Characters.Monkey` ([[2026-12-25 42 Everyone plays as the monkey]]). To change it, replace that model and keep its name; it needs a Humanoid, `HumanoidRootPart`, the standard R15 part names and `BodyBackAttachment`. Do not add a `StarterCharacter` by hand: the server makes it.

## Swapping in the real bag

Put a Model with a PrimaryPart at `ServerStorage.Props.BananaBag`. It sits against `BodyBackAttachment` on the upper torso, instead of the yellow block, with no code change. Keep it within 1.8 wide, 0.7 high and 1.3 deep, with the PrimaryPart as large as the whole bag: that is what fits between the monkey's head and tail. The code tips the bone `Tail1` down while a bag is carried.

## Swapping in the real manager and keycard

`ServerStorage.Characters.Manager` (like a guard model) and `ServerStorage.Props.Keycard` (a Model with a PrimaryPart) replace the stand-ins, with no code change. The card sits against `BodyBackAttachment` on the manager's upper torso.

## Swapping in the real banana gun

Put a Tool with a part named `Handle` at `ServerStorage.Props.BananaGun`. It replaces the yellow block, with no code change. An Attachment `Muzzle` in the handle, looking forward, is where shots are seen to start; without one that is the middle of the handle.

## Testing in Studio

Type in chat while playing: `/arena` (go to the test area), `/weapon` (take the banana gun out, or put it away), `/bag` (get a bag from nowhere, or drop yours), `/card` (get the keycard, or drop it), `/down` (knock yourself down), `/calm` (stars and guards back to the start).
