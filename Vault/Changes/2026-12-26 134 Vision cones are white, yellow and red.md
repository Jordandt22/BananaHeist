# Vision cones are white, yellow and red

Coding is building the guards' vision cones as a stand-in: light on the floor in front of guards within 60 studs, cut off by walls. UI Designer asked the creator: "Should the vision cones use white, yellow and red instead of Coding's pale yellow, orange and red?" The creator: "Use white, yellow, red".

| Guard is | Cone colour |
|---|---|
| Calm | White, faint |
| Noticing you | Banana yellow #FFD23F (`hud-accent`), stronger as the "?" fills |
| Chasing | Red #EF4B4B (`hud-danger`) |

- The yellow and red are the ones the screen already uses: yellow is the suspicion arc, red is danger. Orange is not in the style.
- How faint or strong each one is, is not decided. It is Coding's to tune in `shared/Config/VisionConeConfig` (`CalmColor`, `NoticingColor`, `ChaseColor`).
- No mockup was drawn for the cones. The creator decided the colours from a description, and has not yet seen them in the game.

**For Coding:** put these three colours in `VisionConeConfig`.
