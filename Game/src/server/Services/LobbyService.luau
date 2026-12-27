--!strict
-- Getting ready for a heist: everyone stands in the gathering spot and presses ready. Whoever leaves the
-- spot is not ready any more. HeistService does the countdown.
-- Spot: a part tagged "GatherSpot" that fills the space to stand in. Without one, anywhere will do.
-- Players ask through the remote "SetReady" (true or false).
-- Clients read the player attributes "Ready" and "AtGatherSpot".
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Detection = require(ReplicatedStorage.Shared.Detection)
local Characters = require(script.Parent.Parent.Characters)
local InjuryService = require(script.Parent.InjuryService)

local REMOTE_NAME = "SetReady"
local SPOT_TAG = "GatherSpot"

local LobbyService = {}

local isOpen = false

local function isAtSpot(player: Player): boolean
	local humanoid, root = Characters.getParts(player.Character)
	if not (humanoid and root) or humanoid.Health <= 0 or InjuryService.isDown(player) then
		return false
	end
	local spots = CollectionService:GetTagged(SPOT_TAG)
	for _, spot in spots do
		if spot:IsA("BasePart") and Detection.isInBox(spot.CFrame, spot.Size, root.Position) then
			return true
		end
	end
	return #spots == 0
end

local function setReady(player: Player, ready: boolean)
	player:SetAttribute("Ready", if ready then true else nil)
end

-- Whether each player is in the spot and ready.
function LobbyService.check(): { boolean }
	local crew: { boolean } = {}
	for _, player in Players:GetPlayers() do
		local here = isAtSpot(player)
		player:SetAttribute("AtGatherSpot", if here then true else nil)
		if not here then
			setReady(player, false)
		end
		table.insert(crew, player:GetAttribute("Ready") == true)
	end
	return crew
end

-- Open between heists. Opening and closing both start with nobody ready.
function LobbyService.setOpen(open: boolean)
	isOpen = open
	for _, player in Players:GetPlayers() do
		setReady(player, false)
		player:SetAttribute("AtGatherSpot", nil)
	end
end

function LobbyService.init()
	local remote = Instance.new("RemoteEvent")
	remote.Name = REMOTE_NAME
	remote.OnServerEvent:Connect(function(player, ready: unknown)
		if isOpen and type(ready) == "boolean" then
			setReady(player, ready and isAtSpot(player))
		end
	end)
	remote.Parent = ReplicatedStorage
end

return LobbyService
