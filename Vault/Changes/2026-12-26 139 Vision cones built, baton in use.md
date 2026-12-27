# Vision cones built, baton in use

Coding built the vision cones after the creator said "work on whatever you need to do". They follow the creator's rules in [[2026-12-26 134 Vision cones are white, yellow and red]] and [[2026-12-26 136 Vision cone is a filled area]].

## Vision cones

- One filled area of light on the floor in front of a guard: white when calm, yellow when suspicious, red in a chase. Walls, counters and columns cut it off, with the same sight lines the guards really use.
- It gets shorter while you crouch (27 instead of 45 studs), because guards then notice you from less far. In a chase it stays long.
- **Coding's choices, not creator decisions (`VisionConeConfig`):** it shows for guards within 60 studs and fades over the last 10; how strong each colour is; it is fully yellow early, once the "?" is a fifth full, and then gets stronger.
- Only guards have a cone. Customers do not notice players, so they have none.

## Guard baton

- Guards now hold the approved baton ([[2026-12-26 137 Guard baton approved and in the place]]). The attribute `PropScale` makes it larger for the big (1.5) and round (1.15) guard. It applies to their stand-in gun too.
- When winding up, guards hold the arm 10 degrees outward, so the tall guard's hand stays out of his ear.

## Tested in Play, players moved by script

- All three colours on a real guard, crouching, distance, walls, 60 frames per second in Studio.
- The big guard's real swing knocks a player down. Wind-up and gun looked at on all three guards.
- **Two players:** both screens show the same colours and baton.
- No script errors. Rules for seeing: checked.

## Open

- While winding up, the baton points down behind the guard's back, so from the front you mostly see the raised arm.
- The guards' gun is still a stand-in block.
- Not tested: a phone, three or four players, the cones of the extra guards at 3 stars.
