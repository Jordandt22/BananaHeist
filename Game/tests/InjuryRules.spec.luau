--!strict
-- Spec for server/Services/InjuryRules. Run the whole file through execute_luau (Edit).
local InjuryRules =
	require(game:GetService("ServerScriptService").Server.Services.InjuryRules:Clone()) :: any

local passed, failures = 0, {}
local function test(name: string, actual: any, expected: any)
	if actual == expected then
		passed += 1
	else
		table.insert(failures, `{name}: expected {expected}, got {actual}`)
	end
end

local function canHelp(changes: { [string]: any }): boolean
	local help: { [string]: any } =
		{ samePlayer = false, helperDown = false, targetDown = true, distance = 5, range = 8 }
	for key, value in changes do
		help[key] = value
	end
	return InjuryRules.canHelp(help)
end

test("a teammate close by can help", canHelp({}), true)
test("at the edge of the range", canHelp({ distance = 8 }), true)
test("too far away", canHelp({ distance = 8.1 }), false)
test("not yourself", canHelp({ samePlayer = true }), false)
test("not while down", canHelp({ helperDown = true }), false)
test("not someone who is up", canHelp({ targetDown = false }), false)

test("solo and down", InjuryRules.everyoneDown({ true }), true)
test("solo and up", InjuryRules.everyoneDown({ false }), false)
test("one of two still up", InjuryRules.everyoneDown({ true, false }), false)
test("all four down", InjuryRules.everyoneDown({ true, true, true, true }), true)
test("an empty server is not a lost heist", InjuryRules.everyoneDown({}), false)

return `{passed} passed, {#failures} failed\n` .. table.concat(failures, "\n")
