--!strict
-- Spec for shared/DrillRules. Run the whole file through execute_luau (Edit).
local DrillRules = require(game:GetService("ReplicatedStorage").Shared.DrillRules:Clone()) :: any

local passed, failures = 0, {}
local function test(name: string, actual: any, expected: any)
	if actual == expected then
		passed += 1
	else
		table.insert(failures, `{name}: expected {expected}, got {actual}`)
	end
end

local config = {
	DrillSeconds = 30,
	HeatSeconds = 10,
	CoolFrom = 0.5,
	OverheatAt = 0.8,
	OverheatLeewaySeconds = 0.25,
}
test("cold", DrillRules.getHeat(0, config), 0)
test("half way", DrillRules.getHeat(5, config), 0.5)
test("never above 1", DrillRules.getHeat(50, config), 1)
test("too early to cool", DrillRules.shouldCool(4.9, config), false)
test("time to cool", DrillRules.shouldCool(5, config), true)
test("too late to cool", DrillRules.shouldCool(8, config), false)
test("an early tap does nothing", DrillRules.canCool(4.9, config), false)
test("a tap in time", DrillRules.canCool(6, config), true)
test("a tap that was on its way", DrillRules.canCool(8.2, config), true)
test("a late tap", DrillRules.canCool(8.25, config), false)
test("not overheated while a tap can be on its way", DrillRules.hasOverheated(8.2, config), false)
test("overheated", DrillRules.hasOverheated(8.25, config), true)
test("half the door", DrillRules.advance(0, 15, config), 0.5)
test("goes on where it stopped", DrillRules.advance(0.5, 3, config), 0.6)
test("never past the end", DrillRules.advance(0.9, 30, config), 1)

return `{passed} passed, {#failures} failed\n` .. table.concat(failures, "\n")
