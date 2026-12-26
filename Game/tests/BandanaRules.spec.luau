--!strict
-- Spec for server/Services/BandanaRules. Run the whole file through execute_luau (Edit).
local BandanaRules =
	require(game:GetService("ServerScriptService").Server.Services.BandanaRules:Clone()) :: any

local passed, failures = 0, {}
local function test(name: string, taken: { number }, expected: number)
	local actual = BandanaRules.pick(taken, 4)
	if actual == expected then
		passed += 1
	else
		table.insert(failures, `{name}: expected {expected}, got {actual}`)
	end
end

test("the first player", {}, 1)
test("the second player", { 1 }, 2)
test("the fourth player", { 1, 2, 3 }, 4)
test("a colour someone left behind", { 1, 3, 4 }, 2)
test("join order does not matter", { 3, 1 }, 2)
test("a fifth player shares the first", { 1, 2, 3, 4 }, 1)
test("a sixth player shares the second", { 1, 2, 3, 4, 1 }, 2)

return `{passed} passed, {#failures} failed\n` .. table.concat(failures, "\n")
