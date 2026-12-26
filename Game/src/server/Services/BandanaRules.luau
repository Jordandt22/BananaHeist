--!strict
-- Which bandana colour a new player gets. Pure rules, checked by tests/BandanaRules.spec.luau.
local BandanaRules = {}

-- The first colour nobody wears. With more players than colours, the first of the least worn.
function BandanaRules.pick(taken: { number }, colorCount: number): number
	local wearers = table.create(colorCount, 0)
	for _, index in taken do
		wearers[index] += 1
	end
	local best = 1
	for index = 2, colorCount do
		if wearers[index] < wearers[best] then
			best = index
		end
	end
	return best
end

return BandanaRules
