--!strict
-- Spec for server/Services/CivilianRules. Run the whole file through execute_luau (Edit).
local CivilianRules =
	require(game:GetService("ServerScriptService").Server.Services.CivilianRules:Clone()) :: any

local passed, failures = 0, {}
local function test(name: string, people: { number }, spots: { number }, expected: { number })
	local function toPlaces(list: { number }): { Vector3 }
		local places = {}
		for _, x in list do
			table.insert(places, Vector3.new(x, 0, 0))
		end
		return places
	end
	local assigned = CivilianRules.assignSpots(toPlaces(people), toPlaces(spots))
	local found = {}
	for person in people do
		table.insert(found, tostring(assigned[person] or 0)) -- 0: no spot left
	end
	local actual, wanted = table.concat(found, " "), table.concat(expected, " ")
	if actual == wanted then
		passed += 1
	else
		table.insert(failures, `{name}: expected {wanted}, got {actual}`)
	end
end

test("the nearest spot", { 10 }, { 0, 9, 20 }, { 2 })
test("two people never share one", { 10, 11 }, { 0, 9 }, { 2, 1 })
test("the nearer person gets it, whatever the order", { 20, 10 }, { 0, 9 }, { 1, 2 })
test("more people than spots", { 1, 2, 3 }, { 0 }, { 1, 0, 0 })
test("no spots", { 1 }, {}, { 0 })
test("nobody", {}, { 1 }, {})

return `{passed} passed, {#failures} failed\n` .. table.concat(failures, "\n")
