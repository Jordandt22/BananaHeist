--!strict
-- When the crew can start and drive off. Pure rules, checked by tests/HeistRules.spec.luau.
local HeistRules = {}

export type Member = { down: boolean, inVan: boolean }

-- With everyone ready.
function HeistRules.canStart(ready: { boolean }): boolean
	return #ready > 0 and table.find(ready, false) == nil
end

-- At least one bag, and everyone who is up is in the van. Players who are down can be left behind.
function HeistRules.canLeave(crew: { Member }, bagsInVan: number): boolean
	local anyoneUp = false
	for _, member in crew do
		if not member.down then
			if not member.inVan then
				return false
			end
			anyoneUp = true
		end
	end
	return anyoneUp and bagsInVan > 0
end

return HeistRules
