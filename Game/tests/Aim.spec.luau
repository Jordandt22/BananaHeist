--!strict
-- Spec for the pure parts of Shared/Aim. Run the whole file through execute_luau (Edit).
local Aim = require(game:GetService("ReplicatedStorage").Shared.Aim:Clone()) :: any

local passed, failures = 0, {}
local function test(name: string, actual: unknown, expected: unknown)
	if actual == expected then
		passed += 1
	else
		table.insert(failures, `{name}: expected {expected}, got {actual}`)
	end
end

test("a place on the map", Aim.isPoint(Vector3.new(10, 3, -20)), true)
test("not a number", Aim.isPoint(Vector3.new(0 / 0, 0, 0)), false)
test("infinitely far", Aim.isPoint(Vector3.new(math.huge, 0, 0)), false)
test("far off the map", Aim.isPoint(Vector3.new(20_000, 0, 0)), false)
test("text", Aim.isPoint("10, 3, -20"), false)
test("nothing", Aim.isPoint(nil), false)

local guard = Instance.new("Model")
guard:AddTag("Guard")
local inner = Instance.new("Model")
inner.Parent = guard
local hat = Instance.new("Part")
hat.Parent = inner
test("finds the guard from a part deep inside", Aim.findTagged(hat, "Guard"), guard)
test("finds the guard itself", Aim.findTagged(guard, "Guard"), guard)
test("a different tag", Aim.findTagged(hat, "Manager"), nil)
test("hit nothing", Aim.findTagged(nil, "Guard"), nil)
guard:Destroy()

return `{passed} passed, {#failures} failed\n` .. table.concat(failures, "\n")
