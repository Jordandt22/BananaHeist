--!strict
-- Spec for server/Services/CombatRules. Run the whole file through execute_luau (Edit).
local CombatRules =
	require(game:GetService("ServerScriptService").Server.Services.CombatRules:Clone()) :: any

local passed, failures = 0, {}
local function test(name: string, actual: any, expected: any)
	if actual == expected then
		passed += 1
	else
		table.insert(failures, `{name}: expected {expected}, got {actual}`)
	end
end

test("a hit takes health", CombatRules.afterHit(100, 34), 66)
test("health stops at zero", CombatRules.afterHit(20, 34), 0)
test("the last bit counts", CombatRules.afterHit(20, 20), 0)

local config = { GunStars = 2, GunBeyond = 14, BatonWithin = 9 }
local function pick(held: string?, stars: number, distance: number): string
	return CombatRules.pickWeapon(held, stars, distance, config)
end
test("no guns at 1 star", pick(nil, 1, 40), "Baton")
test("puts the gun away when the stars are gone", pick("Gun", 0, 40), "Baton")
test("draws the gun at 2 stars", pick(nil, 2, 40), "Gun")
test("and at 3", pick("Baton", 3, 40), "Gun")
test("baton when near", pick(nil, 2, 8), "Baton")
test("keeps the gun in between", pick("Gun", 2, 11), "Gun")
test("keeps the baton in between", pick("Baton", 2, 11), "Baton")

local function near(x: number, y: number, z: number): boolean
	return CombatRules.isNear(Vector3.new(x, y, z), 5, 6)
end
test("near", near(3, 0, 4), true)
test("too far", near(3, 0, 4.1), false)
test("on the counter", near(3, 5, 0), true)
test("a floor up", near(3, 7, 0), false)

local ahead = Vector3.new(0, 0, -1)
test("in front", CombatRules.isInFront(ahead, Vector3.new(1, 0, -4), 70), true)
test("behind", CombatRules.isInFront(ahead, Vector3.new(0, 0, 4), 70), false)
test("beside", CombatRules.isInFront(ahead, Vector3.new(4, 0, 0), 70), false)
test("height does not matter", CombatRules.isInFront(ahead, Vector3.new(0, 5, -3), 70), true)
test("on top of it", CombatRules.isInFront(ahead, Vector3.new(0, 3, 0.5), 70), true)

local function pass(point: Vector3): number
	return CombatRules.distanceToPath(Vector3.zero, Vector3.new(10, 0, 0), point)
end
test("beside the path", pass(Vector3.new(5, 3, 0)), 3)
test("past the end", pass(Vector3.new(14, 3, 0)), 5)
test("before the start", pass(Vector3.new(-2, 0, 0)), 2)
test(
	"a flight that goes nowhere",
	CombatRules.distanceToPath(Vector3.zero, Vector3.zero, Vector3.new(0, 2, 0)),
	2
)

return `{passed} passed, {#failures} failed\n` .. table.concat(failures, "\n")
