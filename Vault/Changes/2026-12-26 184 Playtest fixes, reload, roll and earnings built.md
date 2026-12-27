# Playtest fixes, reload, roll and earnings built

2026-12-26, Coding. Follows [[2026-12-26 169 Version 3 started, playtest fixes first]] and [[2026-12-26 171 Version 3 prices, bazooka and glass approved]].

**Built and tested in Studio, one player**

- Customers see a drawn gun: "?" fills, then "!" and a scream, 1 star, and guards within 60 studs come to look. Without a gun they take no notice.
- Hold the right mouse button to aim; letting go puts the gun away. Key 1 still switches it.
- Guards see 36 studs instead of 45, and their cone is fainter. Guards see through glass.
- Guards' bullets fly at 90 studs per second instead of 60.
- Reload: 6 shots in the gun and 6 spare, 2 seconds, on R; an empty gun reloads by itself. Shots left in the gun are kept.
- Roll: crouch while sprinting. Half a second at 30 studs per second, costs a quarter of the stamina.

**Built, not yet tested in a running game**

- Saved player data and earnings: $50 for each bag in the van, for everyone in the crew, nothing after a lost heist. The rules pass their specs, but Studio may not use data stores until "Enable Studio Access to API Services" is on (Game Settings, Security), so no money has been saved or paid yet.
- Bullets and batons missing someone who rolls. The scream is a stand-in sound that nobody has listened to.

**Coding's choices, not creator decisions**

- All numbers above except 6 shots, 2 magazines and $50; the keys R and crouch-while-sprinting; that a roll dodges hits.
- Someone whose save cannot be opened may play, but that visit is not saved and pays nothing. The old save stays as it was.
- Whole glass stops bullets and batons until breaking is built.
