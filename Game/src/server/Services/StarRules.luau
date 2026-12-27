--!strict
-- When the star level goes up. Pure rules, checked by tests/StarRules.spec.luau.
local StarRules = {}

export type Config = { MaxStars: number, RiseSeconds: number }

-- To at least this level, never down.
function StarRules.raiseTo(stars: number, level: number, config: Config): number
	return math.max(stars, math.min(level, config.MaxStars))
end

-- One more, for someone knocked out.
function StarRules.add(stars: number, config: Config): number
	return StarRules.raiseTo(stars, stars + 1, config)
end

-- After this long at the same level. Without a star nobody is looking for you, so nothing happens.
function StarRules.afterSeconds(stars: number, seconds: number, config: Config): number
	if stars == 0 or seconds < config.RiseSeconds then
		return stars
	end
	return StarRules.add(stars, config)
end

return StarRules
