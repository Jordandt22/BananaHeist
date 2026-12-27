--!strict
-- Spec for Shared/Detection. Run the whole file through execute_luau (Edit); it returns a summary.
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared"):Clone() :: any
local Detection = require(Shared.Detection) :: any

local passed, failures = 0, {}
local function test(name: string, fn: () -> ())
	local ok, err = pcall(fn)
	if ok then
		passed += 1
	else
		table.insert(failures, name .. ": " .. tostring(err))
	end
end
local function near(actual: number, expected: number)
	assert(math.abs(actual - expected) < 1e-6, `expected {expected}, got {actual}`)
end
local function check(ok: boolean)
	assert(ok, "check failed")
end

local EYE = Vector3.new(0, 5, 0)
local LOOK = Vector3.new(0, 0, -1)
local function sees(target: Vector3): boolean
	return Detection.isInCone(EYE, LOOK, target, 40, 35)
end

-- Cone
test("sees a target straight ahead", function()
	check(sees(Vector3.new(0, 5, -20)))
end)
test("notices a crouching player from less far, until spotted", function()
	near(Detection.getSightRange(false, false, 40, 0.5), 40)
	near(Detection.getSightRange(true, false, 40, 0.5), 20)
	near(Detection.getSightRange(true, true, 40, 0.5), 40)
end)
test("does not see behind", function()
	check(not sees(Vector3.new(0, 5, 20)))
end)
test("does not see past the range", function()
	check(not sees(Vector3.new(0, 5, -41)))
end)
test("sees just inside the cone edge and not just outside", function()
	local inside, outside = math.rad(34), math.rad(36)
	check(sees(Vector3.new(math.sin(inside) * 20, 5, -math.cos(inside) * 20)))
	check(not sees(Vector3.new(math.sin(outside) * 20, 5, -math.cos(outside) * 20)))
end)
test("jumping does not leave the cone", function()
	check(sees(Vector3.new(0, 12, -5)))
end)
test("a target on the same spot is not seen and does not error", function()
	check(not sees(EYE))
end)

-- Behind
test("knows behind from beside and in front", function()
	local body = CFrame.lookAt(Vector3.new(5, 3, 5), Vector3.new(5, 3, 0)) -- looks along -Z
	check(Detection.isBehind(body, Vector3.new(5, 3, 9), 70))
	check(Detection.isBehind(body, Vector3.new(8, 3, 7), 70)) -- 56 degrees off
	check(not Detection.isBehind(body, Vector3.new(9, 3, 5), 70)) -- beside
	check(not Detection.isBehind(body, Vector3.new(5, 3, 1), 70)) -- in front
end)

-- Fill time
test("fills faster when close", function()
	near(Detection.secondsToFill(0, 40, 1, 3), 1)
	near(Detection.secondsToFill(20, 40, 1, 3), 2)
	near(Detection.secondsToFill(40, 40, 1, 3), 3)
end)
test("fill time is clamped past the range", function()
	near(Detection.secondsToFill(400, 40, 1, 3), 3)
end)

-- Meter
test("fills while seen", function()
	near(Detection.stepMeter(0.25, 0.5, 2, 4), 0.5)
end)
test("drains while unseen", function()
	near(Detection.stepMeter(0.5, 1, nil, 4), 0.25)
end)
test("stays between 0 and 1", function()
	near(Detection.stepMeter(0.9, 10, 1, 4), 1)
	near(Detection.stepMeter(0.1, 10, nil, 4), 0)
end)

-- Zones
test("finds points inside a turned box", function()
	local cframe = CFrame.new(10, 0, 0) * CFrame.Angles(0, math.rad(90), 0)
	local size = Vector3.new(20, 10, 4)
	check(Detection.isInBox(cframe, size, Vector3.new(10, 0, 9)))
	check(not Detection.isInBox(cframe, size, Vector3.new(19, 0, 0)))
end)

-- Config sanity
test("config numbers make sense", function()
	local config = require(Shared.Config.DetectionConfig) :: any
	check(config.NearFillSeconds > 0 and config.NearFillSeconds <= config.FarFillSeconds)
	check(config.DrainSeconds > 0 and config.SightRange > 0)
	check(config.SightHalfAngleDegrees > 0 and config.SightHalfAngleDegrees < 90)
end)

test("distance to a box", function()
	local wall, size = CFrame.new(10, 0, 0), Vector3.new(8, 8, 2)
	near(Detection.distanceToBox(wall, size, Vector3.new(11, 1, 0.5)), 0) -- inside
	near(Detection.distanceToBox(wall, size, Vector3.new(10, 0, 1)), 0) -- on its side
	near(Detection.distanceToBox(wall, size, Vector3.new(10, 0, 6)), 5)
	near(Detection.distanceToBox(wall, size, Vector3.new(3, 0, 0)), 3)
	near(Detection.distanceToBox(wall, size, Vector3.new(3, 0, 5)), 5) -- off a corner
	local turned = wall * CFrame.Angles(0, math.pi / 2, 0)
	assert(
		math.abs(Detection.distanceToBox(turned, size, Vector3.new(10, 0, 6)) - 2) < 1e-4,
		"a turned box"
	)
end)

return `{passed} passed, {#failures} failed\n` .. table.concat(failures, "\n")
