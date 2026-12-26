--!strict
-- Spec for server/Services/GuardBrain. Run the whole file through execute_luau (Edit).
local GuardBrain =
	require(game:GetService("ServerScriptService").Server.Services.GuardBrain:Clone()) :: any

local passed, failures = 0, {}
local function test(name: string, state: string, senses: { [string]: any }, expected: string)
	local full = {
		meter = 0,
		seesPlayer = false,
		unseenSeconds = 0,
		searchSeconds = 0,
		targetDown = false,
	}
	for key, value in senses do
		(full :: any)[key] = value
	end
	local config = { LoseSightSeconds = 1, SearchSeconds = 10 }
	local ok, actual = pcall(GuardBrain.next, state, full, config)
	if ok and actual == expected then
		passed += 1
	else
		table.insert(failures, `{name}: expected {expected}, got {actual}`)
	end
end

test("keeps patrolling with an empty meter", "Patrol", {}, "Patrol")
test("gets suspicious when the meter starts", "Patrol", { meter = 0.1 }, "Suspicious")
test("stays suspicious while draining", "Suspicious", { meter = 0.1 }, "Suspicious")
test("calms down when drained", "Suspicious", { meter = 0 }, "Patrol")
test("chases on a full meter", "Suspicious", { meter = 1, seesPlayer = true }, "Chase")
test("keeps chasing in view", "Chase", { seesPlayer = true }, "Chase")
test("keeps chasing just after losing sight", "Chase", { unseenSeconds = 0.9 }, "Chase")
test("searches after losing sight", "Chase", { unseenSeconds = 1 }, "Search")
test("keeps searching", "Search", { unseenSeconds = 5, searchSeconds = 9 }, "Search")
test("chases again when seen in a search", "Search", { seesPlayer = true }, "Chase")
test("gives up the search", "Search", { unseenSeconds = 11, searchSeconds = 10 }, "Patrol")
test(
	"seeing a player beats giving up",
	"Search",
	{ seesPlayer = true, searchSeconds = 10 },
	"Chase"
)
test("walks off after a catch", "Chase", { targetDown = true }, "Patrol")
test("stops searching for someone who is down", "Search", { targetDown = true }, "Patrol")
test(
	"goes after the next player it sees",
	"Chase",
	{ targetDown = true, seesPlayer = true },
	"Chase"
)

return `{passed} passed, {#failures} failed\n` .. table.concat(failures, "\n")
