# Version 2 plan

**Started 2026-12-26, after the creator playtested version 1.** Moved here from version 1 by the creator, 2026-12-25:

- The drill, the banana peel and the star system (moved 2026-12-26).
- A lobby and start: gathering the crew before a heist (moved 2026-12-26).
- The civilian mechanic (walking, panicking, telling a guard).
- Customer models (old lady, businessman, tourist, jogger, chef). Their sheets are approved: see [[Characters]]. Bank staff models are made in version 1.

## The creator's plan (2026-12-26)

Gameplay:

- Health bars for players and NPCs. Losing all health incapacitates: they lie motionless on the ground.
- A minigame for the drill.
- Vision cones showing players what NPCs can see.
- The five star system; plan only stars 1 to 3 for now.
- Civilians. At 1 star they run to the side of the lobby and crouch, scared.
- A guard who discovers a player chases them with a baton, which knocks them down instantly.
- Guards also have guns, which take health and incapacitate only when it is all gone.

Models:

- Guard baton and gun.
- Icons for player weapons, tools and so on.

UI: whatever these need.

## Approved details (creator, 2026-12-26)

- **Stars:** 1: guards chase with batons and civilians cower. 2: guards draw their guns. 3: extra guards arrive from the street.
- **Guard weapons** (baton and gun) are realistic. The guns take health.
- **Baton:** instant knock down, with a visible wind-up that can be dodged.
- **Guards' health:** a few banana shots knock one out for the rest of the heist. Banana gun ammo becomes limited.
- **Revive:** a teammate gets a player up with half health.
- **Vision cones:** shown only for nearby guards.
- **Drill minigame:** the drill overheats and the player taps to cool it in time.
- **Build order:** health and weapons, then stars and civilians, then the drill.

## Drill and UI rules (creator, 2026-12-26)

- **Drill overheating:** the drill stops and has to be restarted. E, the action key, restarts it (the action button on a phone).
- **Staying with the drill:** a player has to stay with it.
- **Tapping too early:** nothing happens.
- **Banana ammo:** one number, no pickups for now.
- **Guard health:** shown only after a guard is hit, and only nearby.
- **Star messages:** "The guards are on alert", "Guards have drawn their guns", "More guards are arriving".
- **Health:** does not come back by itself.

**Built (as reported by Coding, 2026-12-26):** the drill, with its map marker and UI panel. Coding's own numbers and rules for it are in [[Core Gameplay]] and are not creator decisions.

**Vision cone look (creator, 2026-12-26):** a filled area, not lines. Light white when a guard is calm, yellow when suspicious, red when the player is discovered.

**Built (as reported by Coding, 2026-12-26):** vision cones, as described above. Their length (60 studs) and colour strength are Coding's choices, not creator decisions.

## Banana peel rules (creator, 2026-12-26)

- Each player gets 2 per heist.
- It is dropped on the floor behind the player.
- A guard who steps on it slips and is down for 5 seconds, without losing health.
- Players and customers walk over it safely.

## Lobby and start (creator, 2026-12-26)

- The crew gathers at a spot near the van.
- Each player presses ready.
- The heist starts after a short countdown.
- A separate lobby place and picking outfits can wait for a later version.
- A player must stand on the crew spot to press ready.
- Ready can be taken back, which stops the countdown.
- The countdown is 5 seconds.
- A player alone: the countdown starts as soon as they are ready.
- Someone joining during the countdown stops it until they are ready too.
- Health, stamina and the toolbar show before the heist starts.
- The wording is as UI Designer drew it.

## Playtest notes (creator, 2026-12-26)

Moved to [[version_3_plan]] by the creator ([[2026-12-26 169 Version 3 started, playtest fixes first]]).
