--!strict
-- The words the UI picks from the state of the heist. No engine calls, so it can be tested
-- (spec: Game/tests/HeistText.spec.luau).
export type Facts = {
	hasKeycard: boolean,
	carryingBag: boolean,
	vaultOpen: boolean,
	keycardPlace: string?,
	keycardHolder: string?,
	bagsInVan: number,
	secondsToEscape: number?,
}

local HeistText = {}

function HeistText.countBags(count: number): string
	return if count == 1 then "1 bag" else `{count} bags`
end

-- What to do about a locked vault.
local function getKeycardObjective(facts: Facts): string
	if facts.hasKeycard then
		return "Open the vault with the keycard"
	elseif facts.keycardPlace == "Player" and facts.keycardHolder then
		return `{facts.keycardHolder} has the keycard. Get to the vault`
	elseif facts.keycardPlace == "Floor" then
		return "Pick up the dropped keycard"
	end
	return "Steal the keycard from behind the manager"
end

function HeistText.getObjective(facts: Facts): string
	if facts.secondsToEscape then
		return `Driving off in {math.ceil(math.max(facts.secondsToEscape, 0))}`
	elseif facts.carryingBag then
		return "Get the bag to the van"
	elseif facts.bagsInVan > 0 then
		return `{HeistText.countBags(facts.bagsInVan)} in the van. Get in to leave, or fetch more`
	elseif not facts.vaultOpen then
		return getKeycardObjective(facts)
	end
	return "Fill your bag in the vault"
end

-- "Fill bag" becomes "Hold to fill bag".
function HeistText.getTouchLabel(action: string, holdSeconds: number): string
	if holdSeconds <= 0 or action == "" then
		return action
	end
	return `Hold to {string.lower(string.sub(action, 1, 1))}{string.sub(action, 2)}`
end

function HeistText.formatTime(seconds: number): string
	local whole = math.max(math.floor(seconds), 0)
	return string.format("%d:%02d", whole // 60, whole % 60)
end

return HeistText
