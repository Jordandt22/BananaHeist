--!strict
-- Whether the heist is on. First the crew gathers; it starts once everyone has been ready for the
-- countdown (see LobbyService). Lost once every player is down. Won once a bag is in the van and
-- everyone who is up has stood in it for the countdown: it drives off, and leaves those who are down.
-- Clients read the workspace attributes "HeistState", "StartAt" and "EscapeAt" (server time, during
-- the countdowns) and "HeistSeconds" (how long a won heist took), and the player attributes
-- "AtVan" (in or beside the van) and "InVan". After a heist the crew gathers again.
-- On a server that is the menu the state is "Menu", and nothing ever starts.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local HeistConfig = require(ReplicatedStorage.Shared.Config.HeistConfig)
local VanConfig = require(ReplicatedStorage.Shared.Config.VanConfig)
local BagService = require(script.Parent.BagService)
local BazookaService = require(script.Parent.BazookaService)
local BreakService = require(script.Parent.BreakService)
local CivilianService = require(script.Parent.CivilianService)
local DrillService = require(script.Parent.DrillService)
local GuardService = require(script.Parent.GuardService)
local GunService = require(script.Parent.GunService)
local HeistRules = require(script.Parent.HeistRules)
local InjuryRules = require(script.Parent.InjuryRules)
local InjuryService = require(script.Parent.InjuryService)
local KeycardService = require(script.Parent.KeycardService)
local LobbyService = require(script.Parent.LobbyService)
local MoneyService = require(script.Parent.MoneyService)
local PeelService = require(script.Parent.PeelService)
local StarService = require(script.Parent.StarService)
local VanService = require(script.Parent.VanService)

export type State = "Menu" | "Gathering" | "Playing" | "Leaving" | "Won" | "Lost"

local CHECK_SECONDS = 0.2

local HeistService = {}

local state: State = "Gathering"
local startAt: number? = nil
local escapeAt: number? = nil
local startedAt = 0

local function setState(newState: State)
	state = newState
	Workspace:SetAttribute("HeistState", newState)
	GuardService.setWatching(newState == "Playing")
	LobbyService.setOpen(newState == "Gathering")
end

local function setStartAt(time: number?)
	startAt = time
	Workspace:SetAttribute("StartAt", time)
end

local function setEscapeAt(time: number?)
	escapeAt = time
	Workspace:SetAttribute("EscapeAt", time)
end

local function gather()
	Workspace:SetAttribute("HeistSeconds", nil)
	setState("Gathering")
end

-- The heist itself. Also for testing, without anyone being ready.
function HeistService.begin()
	if state == "Gathering" then
		setStartAt(nil)
		startedAt = os.clock()
		setState("Playing")
	end
end

-- Everything as new, with the crew back at the van.
local function startOver()
	StarService.reset()
	BreakService.reset()
	GuardService.reset()
	CivilianService.reset()
	BagService.reset()
	KeycardService.reset()
	DrillService.reset()
	PeelService.reset()
	InjuryService.reset()
	GunService.reset()
	BazookaService.reset()
	MoneyService.reset()
	VanService.reset()
	gather()
end

local function finish(result: State)
	setEscapeAt(nil)
	setState(result)
	task.delay(HeistConfig.RestartSeconds, startOver)
end

local function checkLost()
	if state ~= "Playing" then
		return
	end
	local downs: { boolean } = {}
	for _, player in Players:GetPlayers() do
		table.insert(downs, InjuryService.isDown(player))
	end
	if InjuryRules.everyoneDown(downs) then
		finish("Lost")
	end
end

-- The van drives off with whoever is in it.
local function leave(riders: { Player })
	setEscapeAt(nil)
	Workspace:SetAttribute("HeistSeconds", os.clock() - startedAt)
	MoneyService.payCrew(BagService.countInVan())
	VanService.leave(riders)
	setState("Leaving")
	task.delay(VanConfig.DoorSeconds + VanConfig.DriveSeconds, finish, "Won" :: State)
end

local function checkReady()
	if not HeistRules.canStart(LobbyService.check()) then
		if startAt then
			setStartAt(nil)
		end
	elseif not startAt then
		setStartAt(Workspace:GetServerTimeNow() + HeistConfig.StartSeconds)
	elseif Workspace:GetServerTimeNow() >= startAt then
		HeistService.begin()
	end
end

local function checkVan()
	local crew: { HeistRules.Member } = {}
	local riders: { Player } = {}
	for _, player in Players:GetPlayers() do
		local down = InjuryService.isDown(player)
		local inVan = VanService.isInside(player)
		local isUpAtVan = not down and (inVan or VanService.isBeside(player))
		if isUpAtVan then
			BagService.putInVan(player)
		end
		VanService.makeRoom(player, inVan and not down)
		if inVan and not down then
			table.insert(riders, player)
		end
		player:SetAttribute("AtVan", if isUpAtVan then true else nil)
		player:SetAttribute("InVan", if inVan and not down then true else nil)
		table.insert(crew, { down = down, inVan = inVan })
	end

	if not HeistRules.canLeave(crew, BagService.countInVan()) then
		if escapeAt then
			setEscapeAt(nil)
		end
	elseif not escapeAt then
		setEscapeAt(Workspace:GetServerTimeNow() + HeistConfig.EscapeSeconds)
	elseif Workspace:GetServerTimeNow() >= escapeAt then
		leave(riders)
	end
end

function HeistService.init(isMenu: boolean)
	LobbyService.init()
	if isMenu then
		setState("Menu")
		return
	end
	gather()
	InjuryService.Changed:Connect(checkLost)
	task.spawn(function()
		while true do
			task.wait(CHECK_SECONDS)
			if state == "Gathering" then
				checkReady()
			elseif state == "Playing" then
				checkVan()
			end
		end
	end)
end

return HeistService
