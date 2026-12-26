--!strict
-- Who can help whom up, and when everyone is down. Pure rules, checked by tests/InjuryRules.spec.luau.
local InjuryRules = {}

export type Help = {
	samePlayer: boolean,
	helperDown: boolean,
	targetDown: boolean,
	distance: number,
	range: number,
}

function InjuryRules.canHelp(help: Help): boolean
	return not help.samePlayer
		and not help.helperDown
		and help.targetDown
		and help.distance <= help.range
end

-- One entry per player: true when down.
function InjuryRules.everyoneDown(downs: { boolean }): boolean
	return #downs > 0 and table.find(downs, false) == nil
end

return InjuryRules
