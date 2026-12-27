# Ideas & Docs handoff (2026-12-26)

## Where things stand

- **Version 1:** done and playtested. Verdict: a good foundation that needs a lot of polishing.
- **Version 2** (`Versions/version_2_plan.md`): all gameplay is in the game, including the lobby and start. Waiting on the banana peel model (3D Modeling 1), then the creator playtests. The creator said to wait for the peel before playtesting.
- **Version 3** (`Versions/version_3_plan.md`): content; planned and approved. **Nothing is to be built until the creator says so.** No briefs sent.
- **Version 4:** polish. **Version 5:** second, larger bank (cameras, traps, harder security) and the trench coat.

## Next steps

1. After the peel model is approved and in: help with the version 2 playtest (lobby, vision cones, loud play with peels, drill; not tested by anyone: a real phone, 3 or 4 players, the lobby after a won heist) and sort what the creator finds into version 2 fixes or version 4 polish.
2. When the creator starts version 3: brief the sessions. Reference pictures are needed first for the bazooka and cosmetics (prompts in `prompts/`, pictures by Image Generator or the creator). Shop and earnings need saved player data and UI mockups.

## Open questions, not decided

- Coding's own numbers and rules for version 2 are marked in `Design/Core Gameplay.md` as not creator decisions.
- How long a drill restart takes; version 3 prices and earnings amounts.

## Working with the creator

- Short, plain answers. One question at the end, only when the decision is theirs, with a recommendation.
- They approve suggestions in batches with "they work"; record them, then brief.
- "Approve" and pictures sent as "here's the ..." count for that item only.
- A version is a step of work like a sprint, not a release.

## Git

- Remote: github.com/Jordandt22/BananaHeist, branch `main`, **public**. Commit and push only when asked.
- `.gitattributes` keeps line endings as they are (notes CRLF, Lua LF).

## Traps

- Notes are CRLF. Take the next change entry number and write the file in the same script; other sessions write entries at the same time.
- Other projects have sessions with the same titles (DeadSeam): check the folder before messaging.
