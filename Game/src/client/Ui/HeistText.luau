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
	drillStarted: boolean?,
}

local STAR_MESSAGES = {
	"The guards are on alert",
	"Guards have drawn their guns",
	"More guards are arriving",
}

local HeistText = {
	-- On the drill panel.
	Drill = table.freeze({
		title = "Drilling the vault door",
		shortTitle = "Drilling", -- where the long one does not fit
		overheated = "Overheated",
		heating = "Heating up",
		cool = "Cool it now",
		restart = "Restart the drill",
		done = "The vault door is open",
	}),
	-- Before the heist.
	Lobby = table.freeze({
		meet = "Meet your crew at the van",
		getReady = "Get ready",
		notReady = "Not ready",
		readyUp = "Ready up",
		ready = "Ready", -- on the touch button
		isReady = "You are ready",
		cancel = "Cancel",
		startsIn = "Heist starts in",
	}),
}

function HeistText.countBags(count: number): string
	return if count == 1 then "1 bag" else `{count} bags`
end

-- What to do about a locked vault.
local function getKeycardObjective(facts: Facts): string
	if facts.hasKeycard then
		return "Open the vault with the keycard"
	elseif facts.keycardPlace == "Player" and facts.keycardHolder then
		return `{facts.keycardHolder} has the keycard. Get to the vault`
	elseif facts.drillStarted then
		return "Drill the vault door open"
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

function HeistText.getReadyCount(ready: number, players: number): string
	return if ready >= players then "Everyone is ready" else `{ready} of {players} ready`
end

-- What changed when a star was added.
function HeistText.getStarMessage(stars: number): string?
	return STAR_MESSAGES[stars]
end

-- What someone gets who is helped up, from the share of their health.
function HeistText.getRevived(share: number): string
	if share >= 1 then
		return "Gets up with full health"
	elseif share == 0.5 then
		return "Gets up with half health"
	end
	return `Gets up with {math.round(share * 100)}% health`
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
