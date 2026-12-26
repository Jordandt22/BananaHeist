# Vault door can swing, phone buttons and screen data ready

The creator approved a swinging vault door in the Map Building session. The code is in the game; the round door model is not yet, so the door in the bank still slides.

## Vault door

- A door model with the attribute `SwingDegrees` spins its wheel for 0.8 seconds and then swings open in 2 seconds. Any other door slides as before. The numbers are in `VaultConfig`.
- People and guards pass through a moving door. It turns solid once nobody stands in it.
- At a new heist it is shut at once.

## Phone buttons

- `Aim` takes the gun out or puts it away with a tap ([[2026-12-25 79 Aim is a tap switch on phones]]). `Shoot` is on only while the gun is out; with a shoot button on screen, a tap elsewhere no longer shoots.
- `Jump` has its own action, and Roblox's jump button is hidden once our button exists.
- Players see no change yet: UI Builder's buttons have to be connected first.

## Data for the screen

Who a guard's warning is about, who is helping a player up and since when, who stands at the van, and how long a won heist took. See [[Technical Architecture]].

## Tested in Play

- A plain test door with the measurements of the round one: swings to the right place, also as seen by a second player; a dummy in its path is not moved, and the door waits for a dummy standing where it ends.
- The biggest guard walks in and out of the open vault, and out while the door is still moving.
- The sliding door still opens.
- On a simulated phone, with test buttons: jump, aim, shoot, aim again, and a tap elsewhere.
- The screen data with two simulated players, including a helper who leaves the game.

## Not tested

The real door model, a real phone, and more than two players.
