--!strict
-- How hot the drill is and when it can be cooled, the same for client and server. `seconds` is the time
-- since it was cold. Pure rules, checked by tests/DrillRules.spec.luau.
local DrillRules = {}

export type Config = {
	DrillSeconds: number,
	HeatSeconds: number,
	CoolFrom: number,
	OverheatAt: number,
	OverheatLeewaySeconds: number,
}

-- 0 (cold) to 1.
function DrillRules.getHeat(seconds: number, config: Config): number
	return math.clamp(seconds / config.HeatSeconds, 0, 1)
end

-- What the player sees: now is the time to cool it.
function DrillRules.shouldCool(seconds: number, config: Config): boolean
	local heat = DrillRules.getHeat(seconds, config)
	return heat >= config.CoolFrom and heat < config.OverheatAt
end

function DrillRules.hasOverheated(seconds: number, config: Config): boolean
	return seconds >= config.OverheatAt * config.HeatSeconds + config.OverheatLeewaySeconds
end

-- Whether the server accepts a tap.
function DrillRules.canCool(seconds: number, config: Config): boolean
	return DrillRules.getHeat(seconds, config) >= config.CoolFrom
		and not DrillRules.hasOverheated(seconds, config)
end

-- How far the door is drilled, 0 to 1, after running this much longer.
function DrillRules.advance(progress: number, seconds: number, config: Config): number
	return math.min(progress + seconds / config.DrillSeconds, 1)
end

return DrillRules
