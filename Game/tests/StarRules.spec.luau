--!strict
-- Spec for server/Services/StarRules. Run the whole file through execute_luau (Edit).
local StarRules =
	require(game:GetService("ServerScriptService").Server.Services.StarRules:Clone()) :: any

local passed, failures = 0, {}
local function test(name: string, actual: any, expected: any)
	if actual == expected then
		passed += 1
	else
		table.insert(failures, `{name}: expected {expected}, got {actual}`)
	end
end

local config = { MaxStars = 3, RiseSeconds = 60 }
test("spotted", StarRules.raiseTo(0, 1, config), 1)
test("spotted again", StarRules.raiseTo(2, 1, config), 2)
test("never above the most", StarRules.raiseTo(0, 5, config), 3)
test("someone knocked out", StarRules.add(1, config), 2)
test("a second one", StarRules.add(2, config), 3)
test("no fourth star", StarRules.add(3, config), 3)
test("time does nothing without a star", StarRules.afterSeconds(0, 500, config), 0)
test("not yet", StarRules.afterSeconds(1, 59.9, config), 1)
test("after a while", StarRules.afterSeconds(1, 60, config), 2)
test("and again", StarRules.afterSeconds(2, 60, config), 3)
test("time stops at the most", StarRules.afterSeconds(3, 600, config), 3)

return `{passed} passed, {#failures} failed\n` .. table.concat(failures, "\n")
