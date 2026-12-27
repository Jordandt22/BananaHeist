# Core gameplay (version 1)

The creator's flow, given 2026-12-25. This is the goal for version 1; more content comes later.

1. Players spawn near their van.
2. They head into the bank.
3. They sneak, or use a weapon to knock down guards.
4. To get into the vault they either:
   - get the keycard from the manager, by sneaking up behind him or by threatening him: with the banana gun pointed at him he stops with his hands up, and a player can go behind and take the card; or
   - drill it open.
5. Everyone carries a bag to move bananas from the vault to the van. A bag holds a limited amount.
6. Players drop the bananas at the van, and choose whether to leave or go back for more.
7. The round ends when the players leave, or when all are knocked down.

**Movement:** crouching, and sprinting with a limited stamina bar.

**Controls:** shift lock is on Alt, not Shift (creator). Current behaviour, chosen by Coding and not yet approved: hold Left Shift to sprint, C to crouch. Shift lock needs "Shift Lock Switch" on in the player's own Roblox settings.

**Version 1 also needs** the bank and all the models finished.

## Details (creator approved, 2026-12-25)

Numbers are starting values, to tune by playing.

- **Leaving:** players get in the van when ready. Once everyone still standing is inside, it drives off after 5 seconds; hopping out cancels. Anyone still knocked down is left behind.
- **Staying longer:** each bag holds one load and the vault has far more than one load per player. The score is what reaches the van; the longer players stay, the more guards turn up.
- **Banana gun:** in version 1 one shot knocked a guard down for 10 seconds. From version 2, a few shots knock a guard out for the rest of the heist and ammo is limited ([[version_2_plan]]). It is loud and raises the wanted stars.
- **Threatening the manager:** he stays frozen for 5 seconds after the aim leaves him, so a solo player can take the card.
- **Drill:** takes 30 seconds, and the noise brings guards. Built in version 2: a player stays with it and taps E to cool it; an overheated drill stops until restarted ([[version_2_plan]]). Coding's choices, **not creator decisions**: anyone can drill without fetching a drill; progress is kept when it stops; restarting takes 3 seconds; about 7 seconds from cold to overheated; starting it gives the first star; guards within 60 studs hear it.
- **Crouch:** slower, and harder to spot. **Sprint:** the stamina bar empties in 4 seconds and refills in 6.
- **Moved to version 2 (creator, 2026-12-26):** the drill, banana peels and the star system (stars 2 and 3, more guards). In version 1 the vault opens with the keycard only.
- **Version 2:** the civilian mechanic. **Version 1 still models all the bank staff** (teller, young clerk, senior advisor and the manager); the customers' models wait for version 2.

## Banana gun as built

The manager stays frozen for 5 seconds after the aim leaves him, as approved.

Chosen by Coding, **not creator decisions** (Changes log, entries 76 and 113): key 1 and left mouse button; 1 star per shot; one star for each guard or customer knocked out; 1 second between shots; 3 shots knock a guard out; 5 shots per player per heist, no refills; 100 studs reach; 40 studs for hands up; guards within 60 studs hear it; a little aiming help; a guard who is hit but still up comes to where the shot came from.

**Creator decision (2026-12-26, as reported by Coding):** one more star every 60 seconds after the first, until 3.

To judge by playing: whether 5 shots per heist is the right amount.

Built so far and what is only Coding's choice: see [[Game Overview]] and the Changes log.
