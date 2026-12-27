--!strict
-- Pure sight and warning-meter maths. No services, so tests/Detection.spec.luau can check it.
local Detection = {}

local function flatten(v: Vector3): Vector3
	return Vector3.new(v.X, 0, v.Z)
end

-- The angle is measured flat, so jumping does not slip out of the cone.
function Detection.isInCone(
	eye: Vector3,
	look: Vector3,
	target: Vector3,
	range: number,
	halfAngleDegrees: number
): boolean
	local offset = target - eye
	if offset.Magnitude > range then
		return false
	end
	local flatOffset, flatLook = flatten(offset), flatten(look)
	if flatOffset.Magnitude < 1e-3 or flatLook.Magnitude < 1e-3 then
		return false
	end
	return flatOffset.Unit:Dot(flatLook.Unit) >= math.cos(math.rad(halfAngleDegrees))
end

-- Crouching helps you go unnoticed, not shake off a guard who already spotted you.
function Detection.getSightRange(
	crouching: boolean,
	spotted: boolean,
	range: number,
	crouchFactor: number
): number
	return if crouching and not spotted then range * crouchFactor else range
end

-- Whether a position is behind a body, for sneaking up on someone.
function Detection.isBehind(body: CFrame, position: Vector3, halfAngleDegrees: number): boolean
	return Detection.isInCone(
		body.Position,
		-body.LookVector,
		position,
		math.huge,
		halfAngleDegrees
	)
end

function Detection.secondsToFill(
	distance: number,
	range: number,
	nearSeconds: number,
	farSeconds: number
): number
	return math.lerp(nearSeconds, farSeconds, math.clamp(distance / range, 0, 1))
end

-- Pass secondsToFill while something suspicious is in view, or nil to drain.
function Detection.stepMeter(
	meter: number,
	dt: number,
	secondsToFill: number?,
	drainSeconds: number
): number
	local change = if secondsToFill then dt / secondsToFill else -dt / drainSeconds
	return math.clamp(meter + change, 0, 1)
end

function Detection.isInBox(cframe: CFrame, size: Vector3, position: Vector3): boolean
	local p = cframe:PointToObjectSpace(position)
	return math.abs(p.X) <= size.X / 2
		and math.abs(p.Y) <= size.Y / 2
		and math.abs(p.Z) <= size.Z / 2
end

-- From a place to the nearest point of a box, 0 inside it.
function Detection.distanceToBox(cframe: CFrame, size: Vector3, position: Vector3): number
	local p = cframe:PointToObjectSpace(position)
	return (p - p:Max(-size / 2):Min(size / 2)).Magnitude
end

return Detection
