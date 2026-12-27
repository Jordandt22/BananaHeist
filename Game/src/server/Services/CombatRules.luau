--!strict
-- Health, the guards' baton and their gun. Pure rules, checked by tests/CombatRules.spec.luau.
local CombatRules = {}

export type Weapon = "Baton" | "Gun"

local FLAT = Vector3.new(1, 0, 1)

function CombatRules.afterHit(health: number, damage: number): number
	return math.max(health - damage, 0)
end

-- The gap between the two distances stops a guard from swapping back and forth.
function CombatRules.pickWeapon(
	held: Weapon?,
	stars: number,
	distance: number,
	config: { GunStars: number, GunBeyond: number, BatonWithin: number }
): Weapon
	if stars < config.GunStars then
		return "Baton"
	end
	local limit = if held == "Gun" then config.BatonWithin else config.GunBeyond
	return if distance > limit then "Gun" else "Baton"
end

function CombatRules.isNear(offset: Vector3, reach: number, height: number): boolean
	return (offset * FLAT).Magnitude <= reach and math.abs(offset.Y) <= height
end

-- Whether something is in front of a guard. Right on top of it always counts.
function CombatRules.isInFront(look: Vector3, offset: Vector3, halfAngleDegrees: number): boolean
	local flatLook, flatOffset = look * FLAT, offset * FLAT
	if flatOffset.Magnitude < 1 or flatLook.Magnitude < 1e-3 then
		return true
	end
	return flatLook.Unit:Dot(flatOffset.Unit) >= math.cos(math.rad(halfAngleDegrees))
end

-- How near a flight from one place to another comes to a point.
function CombatRules.distanceToPath(from: Vector3, to: Vector3, point: Vector3): number
	local path = to - from
	local lengthSquared = path:Dot(path)
	local along = if lengthSquared > 0
		then math.clamp((point - from):Dot(path) / lengthSquared, 0, 1)
		else 0
	return (from + path * along - point).Magnitude
end

return CombatRules
