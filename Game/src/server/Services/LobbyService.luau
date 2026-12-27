--!strict
-- Getting ready for a heist: everyone presses ready. HeistService does the countdown.
-- Without the lobby screen (RoomConfig.HasLobby) they do it in the gathering spot, and whoever leaves
-- the spot is not ready any more. With it the screen covers the street, so the monkeys are held where
-- they stand until the heist starts.
-- Spot: a part tagged "GatherSpot" that fills the space to stand in. Without one, anywhere will do.
-- Players ask through the remote "SetReady" (true or false).
-- Clients read the player attributes "Ready" and "AtGatherSpot".
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local RoomConfig = require(ReplicatedStorage.Shared.Config.RoomConfig)
local Detection = require(ReplicatedStorage.Shared.Detection)
local Characters = require(script.Parent.Parent.Characters)
local InjuryService = require(script.Parent.InjuryService)

local REMOTE_NAME = "SetReady"
local LANDED_WITHIN = 0.3 -- studs; new characters appear a little above the floor
local SPOT_TAG = "GatherSpot"

local LobbyService = {}

local isOpen = false

local function isAtSpot(player: Player): boolean
	local humanoid, root = Characters.getParts(player.Character)
	if not (humanoid and root) or humanoid.Health <= 0 or InjuryService.isDown(player) then
		return false
	end
	if RoomConfig.HasLobby then
		return true
	end
	local spots = CollectionService:GetTagged(SPOT_TAG)
	for _, spot in spots do
		if spot:IsA("BasePart") and Detection.isInBox(spot.CFrame, spot.Size, root.Position) then
			return true
		end
	end
	return #spots == 0
end

local function hold(player: Player)
	local humanoid, root = Characters.getParts(player.Character)
	local floor = if root and not root.Anchored then Characters.findFloor(root.Position) else nil
	if humanoid and root and floor then
		local standing = humanoid.HipHeight + root.Size.Y / 2
		root.Anchored = root.Position.Y - floor.Y < standing + LANDED_WITHIN
	end
end

local function letGo(player: Player)
	local _, root = Characters.getParts(player.Character)
	if root and root.Anchored then
		root.Anchored = false
		root:SetNetworkOwner(player)
	end
end

function LobbyService.setReady(player: Player, ready: boolean)
	player:SetAttribute("Ready", if ready then true else nil)
end

-- Whether each player is in the spot and ready.
function LobbyService.check(): { boolean }
	local crew: { boolean } = {}
	for _, player in Players:GetPlayers() do
		if RoomConfig.HasLobby then
			hold(player)
		end
		local here = isAtSpot(player)
		player:SetAttribute("AtGatherSpot", if here then true else nil)
		if not here then
			LobbyService.setReady(player, false)
		end
		table.insert(crew, player:GetAttribute("Ready") == true)
	end
	return crew
end

-- Open between heists. Opening and closing both start with nobody ready.
function LobbyService.setOpen(open: boolean)
	local isStarting = isOpen and not open
	isOpen = open
	for _, player in Players:GetPlayers() do
		LobbyService.setReady(player, false)
		player:SetAttribute("AtGatherSpot", nil)
		if RoomConfig.HasLobby and isStarting then
			letGo(player)
		end
	end
end

function LobbyService.init()
	local remote = Instance.new("RemoteEvent")
	remote.Name = REMOTE_NAME
	remote.OnServerEvent:Connect(function(player, ready: unknown)
		if isOpen and type(ready) == "boolean" then
			LobbyService.setReady(player, ready and isAtSpot(player))
		end
	end)
	remote.Parent = ReplicatedStorage
end

return LobbyService
