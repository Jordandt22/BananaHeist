--!strict
-- Who hides where. Pure rules, checked by tests/CivilianRules.spec.luau.
local CivilianRules = {}

-- For each person the number of the nearest spot that is still free, or none when all are taken.
-- The shortest way goes first, so nobody runs past a spot next to them.
function CivilianRules.assignSpots(people: { Vector3 }, spots: { Vector3 }): { [number]: number }
	local ways: { { person: number, spot: number, distance: number } } = {}
	for person, position in people do
		for spot, place in spots do
			table.insert(
				ways,
				{ person = person, spot = spot, distance = (place - position).Magnitude }
			)
		end
	end
	table.sort(ways, function(a, b)
		return a.distance < b.distance
	end)
	local assigned: { [number]: number } = {}
	local taken: { [number]: boolean } = {}
	for _, way in ways do
		if not assigned[way.person] and not taken[way.spot] then
			assigned[way.person] = way.spot
			taken[way.spot] = true
		end
	end
	return assigned
end

return CivilianRules
