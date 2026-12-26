# Choosing when to leave built

The creator told Coding to build it. The rules are the ones approved in [[Core Gameplay]]: get in the van when ready; once everyone still standing is inside, it drives off after 5 seconds; hopping out cancels; anyone knocked down is left behind.

## How it plays now

- Bags are still handed in from beside the van. Only standing **inside** the van counts for leaving, so players can hand in a bag and go back for more.
- The vault holds 20 bags instead of 4.
- When it leaves, the rear doors shut and the van drives down the street with everyone in it, seen from behind. The win screen comes 3.6 seconds later.

## Chosen by Coding, not creator decisions

- 20 bags: five loads each for a crew of four.
- The van still needs at least one bag before it leaves, so nobody drives off empty by accident.
- Guards are too wide for the van, so inside it you are safe. They search around it.
- The camera shot, and how long the drive takes (`VanConfig`).

## Tested in Play, players moved by script

- One player: handing in from beside, getting in, hopping out during the countdown, leaving, and the van back in place for the next heist.
- A full heist with two loads and active guards, won in 1:08. On other tries guards caught the player on the second trip, and the bag already in the van was lost with the heist.
- The real keycard and card reader: stolen, dropped, picked up, used; the lamp goes from red to green.
- A guard who saw the player in the van ran up to it and searched around it for 12 seconds without getting in.
- Two players: no countdown while one is outside; leaving without a teammate who is down; both riding together, seen from the second player's screen.
- `HeistRules` spec: 8 passed. No errors from the scripts.

## Not tested

Three or four players in the van, and a phone.
