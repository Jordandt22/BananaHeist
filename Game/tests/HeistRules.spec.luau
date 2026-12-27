--!strict
-- Spec for server/Services/HeistRules. Run the whole file through execute_luau (Edit).
local HeistRules =
	require(game:GetService("ServerScriptService").Server.Services.HeistRules:Clone()) :: any

local passed, failures = 0, {}
local function test(name: string, crew: { any }, bags: number, expected: boolean)
	local actual = HeistRules.canLeave(crew, bags)
	if actual == expected then
		passed += 1
	else
		table.insert(failures, `{name}: expected {expected}, got {actual}`)
	end
end

local inVan = { down = false, inVan = true }
local outside = { down = false, inVan = false }
local down = { down = true, inVan = false }
local downInVan = { down = true, inVan = true }

test("solo with a bag", { inVan }, 1, true)
test("solo without a bag", { inVan }, 0, false)
test("solo outside the van", { outside }, 1, false)
test("waits for a teammate", { inVan, outside }, 2, false)
test("the whole crew", { inVan, inVan, inVan, inVan }, 1, true)
test("can leave someone who is down", { inVan, down }, 1, true)
test("nobody up to drive", { downInVan }, 1, false)
test("an empty server", {}, 1, false)

local function testStart(name: string, ready: { boolean }, expected: boolean)
	if HeistRules.canStart(ready) == expected then
		passed += 1
	else
		table.insert(failures, `{name}: expected {expected}`)
	end
end

testStart("starts alone", { true }, true)
testStart("starts with everyone ready", { true, true, true, true }, true)
testStart("waits for one who is not ready", { true, false, true }, false)
testStart("does not start an empty server", {}, false)

return `{passed} passed, {#failures} failed\n` .. table.concat(failures, "\n")
