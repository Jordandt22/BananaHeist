# Teller and clerk behind the counter

The creator said yes to placing them. The bank teller and the young clerk stand behind the teller counter, facing the lobby, each between two green lamps. Saved as version 77.

![[Teller counter 2026-12-26.jpg]]

- **Decoration only:** they stand still and no code uses them. Noticing players and panicking stays in [[version_2_plan]].
- **Added by Map Building, not asked for by the creator:** a wooden step behind the counter, 1.5 high. On the floor only their eyes and hair showed over the counter from the lobby.
- **In the place:** `Workspace.Bank.TellerArea.Staff` holds `Teller` (x 2.4) and `Clerk` (x 12), both at z 6.8, with `HumanoidRootPart` anchored and the name tags off. The step is `TellerArea.StaffStep`, x -9.5 to 18.5, z 5.5 to 8.3, top at Y 2.5. The spot at x -7.2 is free for the senior advisor.
- **Tested in Play, one player moved by script:** feet on the step; the way through the counter gap to the office and the way behind the step are free; the player has to jump to get onto the step. One guard caught the player at three places on the step and on the floor behind it, in 2.7 to 5 s. Before the step was added, both guards kept walking their rounds. No console errors.
- **Not tested:** shooting the teller or the clerk; from the code, nothing should happen.
