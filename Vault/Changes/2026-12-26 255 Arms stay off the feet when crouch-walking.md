# Arms stay off the feet when crouch-walking

The creator said "Fix the arms": while crouch-walking the hands swung through the feet, seen by 3D Modeling 1 while testing the boots ([[2026-12-26 254 Black boots in the place]]).

- **Cause:** the code's crouch bent the legs and the body but not the arms. The body leans forward 50 degrees, so the arms of the walk animation swung back and down to the feet, up to 0.56 studs into the road.
- **Now:** the arms go up by as much as the body leans. Empty hands also have bent elbows, point a little outward and swing half as far. Measured while crouch-walking: no hand touches a foot, a leg, the head or the road (lowest 0.19 studs above it).
- **Weapons:** the gun's barrel is level as before, and the bazooka's own pose is not changed. The free left arm is fixed too.
- **Drill:** a crouched driller's arm is now level; before, it pointed down with the body.
- **Boots:** the forearm still comes close to the top of the boot. In the pictures it does not show. With the bazooka in a crouch the right forearm comes closest, because of the bazooka's own pose.
- **Tested** alone on a computer: standing and walking crouched, empty bag and full bag, gun, bazooka, drawing and putting away the gun while crouched, standing up. The drill was tested by its pose only, not at the vault. No script errors.
- **Not tested:** a phone, how other players see it, the feel while playing.
- In `client/CrouchPose`, `CrouchPoseController` and `BazookaPose`. It goes along with the next save of the place.
