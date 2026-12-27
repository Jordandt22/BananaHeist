--!strict
-- Spec for client/Ui/HeistText. Run the whole file through execute_luau (Edit).
local StarterPlayer = game:GetService("StarterPlayer")
local HeistText =
	require((StarterPlayer.StarterPlayerScripts :: any).Client.Ui.HeistText:Clone()) :: any

local passed, failures = 0, {}
local function test(name: string, actual: string, expected: string)
	if actual == expected then
		passed += 1
	else
		table.insert(failures, `{name}: expected "{expected}", got "{actual}"`)
	end
end

local function objective(changes: { [string]: any }): string
	local facts: { [string]: any } =
		{ hasKeycard = false, carryingBag = false, vaultOpen = false, bagsInVan = 0 }
	for key, value in changes do
		facts[key] = value
	end
	return HeistText.getObjective(facts)
end

test(
	"the card is on the manager",
	objective({ keycardPlace = "Manager" }),
	"Steal the keycard from behind the manager"
)
test("you have the card", objective({ hasKeycard = true }), "Open the vault with the keycard")
test(
	"a teammate has the card",
	objective({ keycardPlace = "Player", keycardHolder = "Mango" }),
	"Mango has the keycard. Get to the vault"
)
test("the card is dropped", objective({ keycardPlace = "Floor" }), "Pick up the dropped keycard")
test(
	"the drill is on the door",
	objective({ keycardPlace = "Manager", drillStarted = true }),
	"Drill the vault door open"
)
test(
	"a keycard in hand beats the drill",
	objective({ hasKeycard = true, drillStarted = true }),
	"Open the vault with the keycard"
)
test("the vault is open", objective({ vaultOpen = true }), "Fill your bag in the vault")
test(
	"carrying beats everything but the countdown",
	objective({ carryingBag = true, hasKeycard = true, bagsInVan = 2 }),
	"Get the bag to the van"
)
test(
	"one bag in the van",
	objective({ vaultOpen = true, bagsInVan = 1 }),
	"1 bag in the van. Get in to leave, or fetch more"
)
test(
	"the countdown comes first",
	objective({ carryingBag = true, secondsToEscape = 2.2 }),
	"Driving off in 3"
)
test("a late countdown stays at 0", objective({ secondsToEscape = -0.4 }), "Driving off in 0")
test("some are ready", HeistText.getReadyCount(2, 4), "2 of 4 ready")
test("all are ready", HeistText.getReadyCount(4, 4), "Everyone is ready")
test("alone and not ready", HeistText.getReadyCount(0, 1), "0 of 1 ready")
test("three stars", HeistText.getStarMessage(3), "More guards are arriving")
test("helped up with half", HeistText.getRevived(0.5), "Gets up with half health")
test("helped up with some", HeistText.getRevived(0.35), "Gets up with 35% health")
test("a hold on touch", HeistText.getTouchLabel("Fill bag", 3), "Hold to fill bag")
test("a tap on touch", HeistText.getTouchLabel("Pick up", 0), "Pick up")
test("a time", HeistText.formatTime(272.9), "4:32")
test("a short time", HeistText.formatTime(5), "0:05")

return `{passed} passed, {#failures} failed\n` .. table.concat(failures, "\n")
