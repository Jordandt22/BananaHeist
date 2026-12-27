# Health, baton and guard guns built

The first part of [[version_2_plan]], after the creator said the sessions can start version 2. Data and remotes: [[Technical Architecture]].

- **Players:** 100 health, no healing by itself. At zero they lie still. A teammate gets them up with 50.
- **Guards:** 100 health. Three banana shots knock one out for the rest of the heist (before: one shot, 10 seconds). One that is hit but still up comes to where the shot came from.
- **Banana gun:** 5 shots per player per heist, no refills.
- **Baton:** knocks down at once. The guard raises it for 0.8 seconds while walking slowly, then stands still for 0.9 seconds.
- **Cork gun:** from 2 stars, against players more than 14 studs away. A cork takes 20 health and flies at 60 studs per second.

**Not creator decisions.** All these numbers are my starting values (`HealthConfig`, `GuardWeaponConfig`, `GunConfig`), except the half health. So is this rule, because guns need a way to come out: **knocking a guard out raises 2 stars** (`StarConfig.GuardOutStars`).

**Also fixed:** chasing guards kept walking back to the start of each new path. On an open street that brought them to about 9 studs per second instead of 14, so they now chase faster than in the version the creator played.

## Tested in Play, players moved by script

- **Baton:** hits someone standing on the floor, on the teller counter and on the step behind it (the guard needs about 9 seconds to walk around). Reacting after a quarter second, walking away or aside dodges it. Reacting after almost half a second: away worked, aside did not.
- **Corks:** running straight away for 9.7 seconds, 4 hits, measured before the corks were slowed from 80 to 60. Weaving, after that: 1 hit in 11.6 seconds.
- **Banana gun:** 100, 66, 32, out. No shot after the fifth. Both guards stay out and lie still, and are back after a reset.
- **Two players:** down after five hits of 20, helped up with 50 while the heist goes on, the baton only hits the one in reach, corks pass over someone who is down, and both screens show the same corks.
- No console errors. Rules: 23 checks passed.

## Open

- Plain blocks for the baton and the gun, stand-in poses and sounds. No health bars or shot counter yet, only the Studio test line.
- The manager and civilians have no health yet; that comes with the civilians.
- Not tested: three or four players, a phone, a full heist with the new rules.
