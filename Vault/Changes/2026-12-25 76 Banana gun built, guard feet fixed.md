# Banana gun built, guard feet fixed

The second of the three features the creator sent to Coding from [[Core Gameplay]]. Choosing when to leave comes next. The gun is a yellow block until there is a model.

## What it does

- Everyone starts with a banana gun, put away. **1** takes it out or puts it away; the left mouse button shoots.
- While it is out the camera looks over the shoulder, the monkey faces where you look and there is a crosshair. It turns yellow on a guard, or on the manager when he is near enough.
- A shot knocks a guard down for 10 seconds (creator approved). Then he gets up and searches.
- Aiming at the manager makes him stand still with his hands up, until 5 seconds after you stop aiming (creator approved). Going behind him and taking the card then works as usual.
- A shot is loud: guards within 60 studs come and look, and the first star is raised.
- Holding the gun makes you suspicious. It is put away when you are knocked down and at the start of a new heist.

## Chosen by Coding, not decided by the creator

| Choice | Value |
|---|---|
| Keys | 1 and the left mouse button |
| A shot raises | 1 star |
| Time between shots | 1 second, no limit on shots |
| Reach | 100 studs for a shot, 40 for hands up |
| Help with aiming | a shot counts when it passes within 2 studs of where a guard is or was in the last 0.4 seconds |

The numbers are in `GunConfig` and `StarConfig`. The help is there because players see a walking guard slightly late: without it about a third of the shots that looked right missed.

## Guard feet

The round guard's feet sink up to 0.35 studs into the floor when it walks, was 0.50. The big guard only improves from about 0.55 to 0.50: the rest comes from the leg movement in the walk clip, so it needs its own walk animation.

## Stand-ins

The gun block, crosshair, flying banana, sounds and hands-up pose.

## Tested in Play, in the new bank

- Shots with a yellow crosshair: 40 of 40 hit with 127 ms of delay; 29 of 31 while running sideways.
- All three guards fall, lie flat, and get up by themselves and at a new heist.
- A scripted heist with the gun, played through once: card, vault, bag, van, won in 49 seconds with 6 shots and 6 guards down. An earlier try, with the gun out from the street, was lost.
- Two simulated players see each other's gun, shots, falling guards and the manager's raised hands.
- `Aim` rules: 10 of 10.

## Not tested

- A phone or controller: there is no shoot button on a phone yet. More than two players. First person, and shift lock together with the gun.

## Worth deciding after playing

One guard per second with unlimited shots makes the heist easy: every shot in the won heist knocked a guard down.
