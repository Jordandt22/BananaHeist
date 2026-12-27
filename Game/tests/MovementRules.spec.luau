--!strict
-- Spec for Shared/MovementRules. Run the whole file through execute_luau (Edit).
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared"):Clone() :: any
local MovementRules = require(Shared.MovementRules) :: any

local CONFIG = { SprintSeconds = 4, RefillSeconds = 6, RecoverShare = 0.25 }
local SPEEDS = { WalkSpeed = 16, SprintSpeed = 22, CrouchSpeed = 8 }

local passed, failures = 0, {}
local function test(name: string, fn: () -> ())
	local ok, err = pcall(fn)
	if ok then
		passed += 1
	else
		table.insert(failures, name .. ": " .. tostring(err))
	end
end
local function step(share: number, winded: boolean, dt: number, sprinting: boolean): any
	return MovementRules.stepStamina({ share = share, winded = winded }, dt, sprinting, CONFIG)
end
local function check(ok: boolean)
	assert(ok, "check failed")
end
local function near(actual: number, expected: number)
	assert(math.abs(actual - expected) < 1e-6, `expected {expected}, got {actual}`)
end

test("sprinting drains a full bar in SprintSeconds", function()
	near(step(1, false, 1, true).share, 0.75)
	near(step(1, false, 4, true).share, 0)
end)
test("resting refills an empty bar in RefillSeconds", function()
	near(step(0, true, 3, false).share, 0.5)
end)
test("the bar stays between empty and full", function()
	near(step(0.1, false, 10, true).share, 0)
	near(step(0.9, false, 10, false).share, 1)
end)
test("running empty makes you winded", function()
	check(step(0.1, false, 1, true).winded)
end)
test("a low bar alone does not", function()
	check(not step(0.2, false, 0.1, true).winded)
end)
test("winded lasts until the bar has recovered", function()
	check(step(0, true, 1, false).winded)
	check(not step(0.2, true, 1, false).winded)
end)
local ROLL = { RollSeconds = 0.5, RollGapSeconds = 0.5, RollStaminaShare = 0.25 }
local function canRoll(share: number, winded: boolean, sinceLast: number): boolean
	return MovementRules.canRoll({ share = share, winded = winded }, sinceLast, ROLL)
end
test("a roll needs stamina and a gap after the last one", function()
	check(canRoll(1, false, math.huge))
	check(canRoll(0.25, false, 1))
	check(not canRoll(0.2, false, math.huge))
	check(not canRoll(1, false, 0.9))
	check(not canRoll(0.5, true, math.huge))
end)
test("speeds, with crouching before sprinting", function()
	near(MovementRules.getSpeed(false, false, SPEEDS), 16)
	near(MovementRules.getSpeed(false, true, SPEEDS), 22)
	near(MovementRules.getSpeed(true, false, SPEEDS), 8)
	near(MovementRules.getSpeed(true, true, SPEEDS), 8)
end)
test("sprinting beats a chasing guard and walking beats a patrolling one", function()
	local movement = require(Shared.Config.MovementConfig) :: any
	local guard = require(Shared.Config.GuardConfig) :: any
	check(movement.SprintSpeed > movement.WalkSpeed)
	check(movement.WalkSpeed > guard.ChaseSpeed)
	check(movement.CrouchSpeed < movement.WalkSpeed)
end)

return `{passed} passed, {#failures} failed\n` .. table.concat(failures, "\n")
