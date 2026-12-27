# Lobby and start in the game

Coding built the rules from [[2026-12-26 144 Lobby and start approved]] and [[2026-12-26 148 Lobby rules approved]].

- The crew gathers in the yellow ring by the van. **E** (X on a controller) says you are ready, and takes it back.
- Once everyone is ready a 5 second countdown runs, then the heist starts. It stops if someone takes ready back, leaves the spot or joins.
- After every heist, won or lost, the crew gathers again.
- **Coding's choices:** leaving the spot takes your ready back; while gathering, players may walk around, guards ignore them, nothing can be taken and nobody gets hurt.
- **Fixed on the way:** after winning, the camera stayed on the empty street instead of going back to your monkey.
- For testing, `/go` in chat starts a heist without getting ready.

Tested alone, with two players, and with a third joining and leaving. Not tested: controller, phone, four players. A plain text button is shown until UI Builder's approved one is in ([[2026-12-26 149 Lobby and start look approved]]). See [[Technical Architecture]].
