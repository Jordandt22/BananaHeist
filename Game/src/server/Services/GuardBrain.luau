--!strict
-- What a guard does next. Pure rules, checked by tests/GuardBrain.spec.luau.
local GuardBrain = {}

-- "Down": knocked out by the banana gun until the next heist, or slipped on a peel. No rules apply.
export type State = "Patrol" | "Suspicious" | "Chase" | "Search" | "Down"

export type Senses = {
	meter: number, -- 0 to 1
	seesPlayer: boolean, -- someone it should chase is in view
	unseenSeconds: number, -- since it last saw the player it is chasing
	searchSeconds: number, -- spent on this search
	targetDown: boolean, -- the player it is after has been knocked down
}

export type Config = { LoseSightSeconds: number, SearchSeconds: number }

function GuardBrain.next(state: State, senses: Senses, config: Config): State
	local spotted = state == "Chase" or state == "Search"
	if spotted and senses.targetDown and not senses.seesPlayer then
		return "Patrol" -- walks off, so a teammate gets a chance to help
	end
	if state == "Chase" then
		local lost = not senses.seesPlayer and senses.unseenSeconds >= config.LoseSightSeconds
		return if lost then "Search" else "Chase"
	elseif state == "Search" then
		if senses.seesPlayer then
			return "Chase"
		end
		return if senses.searchSeconds >= config.SearchSeconds then "Patrol" else "Search"
	end
	if senses.meter >= 1 then
		return "Chase"
	end
	return if senses.meter > 0 then "Suspicious" else "Patrol"
end

return GuardBrain
