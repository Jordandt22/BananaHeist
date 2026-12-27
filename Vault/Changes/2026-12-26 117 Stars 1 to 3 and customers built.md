# Stars 1 to 3 and customers built

The second part of [[version_2_plan]], which the creator told Coding to build and then stop. Data for other sessions: [[Technical Architecture]].

- **1 star:** all six customers run to their own crouching spot on the left side of the lobby within 6 seconds, and stay there, hands on their head and trembling, until the next heist.
- **2 stars:** guards draw their guns, as before. Their shots now look like small copper bullets instead of corks, because [[2026-12-26 111 Guard weapons are realistic]]. Damage and speed are the same.
- **3 stars:** two extra guards come running from the left end of the road, 1.5 seconds apart, to where the nearest player who is up was at that moment. After that they share a patrol route. They are gone in the next heist.
- **Customers have health** (100). Three banana shots knock one out for the rest of the heist.

## How stars go up

The creator's idea in [[Game Overview]]: being seen or loud, hurting NPCs, and time passing after being spotted. How exactly is **Coding's choice, not a creator decision** (`StarConfig`):

- Being spotted or firing the banana gun: at least 1 star.
- Each guard or customer knocked out: one star more. This replaces "knocking a guard out raises 2 stars" from entry 113; the first one still ends at 2.
- Every 60 seconds after the first star: one star more, until 3. So hiding for two minutes also brings the extra guards.

Also Coding's choices: all numbers in `CivilianConfig`, customers' health, and that customers and the manager walk through each other and through guards. Guards still bump into each other.

## Tested in Play, players moved by script

- Customers walk their routes, hide, and are calm and back on their routes after a lost heist, also the one who was knocked out.
- Shooting a customer: 66, 32, out; stars 1, 1, 2.
- The time rule: 2 stars after 60.0 seconds.
- Extra guards reach a player in the staff hall in about 21 seconds, through the front doors and the staff doors.
- **Two players:** both screens show the same stars, customers and guards; the extra guards pass someone who is down and go for the one who is up.
- No console errors from the game. Rules: 17 checks passed.

## Open

- Customers are plain coloured dummies until models are in `ServerStorage.Characters.Customers`. Pose and sounds are stand-ins.
- Customers do not notice players or tell a guard, as [[Stealth and Detection]] says; the version 2 plan only has them hide.
- Hurting customers costs no points, because there are no points yet. The manager still has no health. The teller and clerk do not react.
- Not tested: three or four players, a phone, a full heist with the new rules.
