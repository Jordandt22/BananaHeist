--!strict
-- Shots in the gun and spare shots. Pure rules, checked by tests/MagazineRules.spec.luau.
local MagazineRules = {}

function MagazineRules.canReload(loaded: number, spare: number, size: number): boolean
	return loaded < size and spare > 0
end

-- Shots still in the gun are kept: it is only topped up. Returns what is in the gun and what is left over.
function MagazineRules.reload(loaded: number, spare: number, size: number): (number, number)
	local moved = math.clamp(size - loaded, 0, spare)
	return loaded + moved, spare - moved
end

return MagazineRules
