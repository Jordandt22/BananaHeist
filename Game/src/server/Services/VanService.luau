--!strict
-- The getaway van: who is standing in it, and holding them still while it drives off. The drive itself
-- is only shown, by client/Controllers/VanController; on the server the van stays parked.
-- Around the van: a part tagged "GetawayVan", where bags are handed in.
-- The van: a model tagged "VanModel" with a part named "Bay" that fills the space to stand in. Without
-- one, standing around the van counts as being in it.
-- Clients read the workspace attribute "LeftAt" (server time) from the moment the van leaves until the
-- next heist.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Detection = require(ReplicatedStorage.Shared.Detection)
local Bodies = require(script.Parent.Parent.Bodies)
local Characters = require(script.Parent.Parent.Characters)

local AREA_TAG = "GetawayVan"
local MODEL_TAG = "VanModel"
local BAY_NAME = "Bay"

local VanService = {}

local riders: { [Player]: Model } = {} -- who passes through the others now

local function isInAny(player: Player, parts: { Instance }): boolean
	local humanoid, root = Characters.getParts(player.Character)
	if not (humanoid and root and humanoid.Health > 0) then
		return false
	end
	for _, part in parts do
		if part:IsA("BasePart") and Detection.isInBox(part.CFrame, part.Size, root.Position) then
			return true
		end
	end
	return false
end

-- Near enough to hand in a bag.
function VanService.isBeside(player: Player): boolean
	return isInAny(player, CollectionService:GetTagged(AREA_TAG))
end

function VanService.isInside(player: Player): boolean
	local bays: { Instance } = {}
	for _, van in CollectionService:GetTagged(MODEL_TAG) do
		local bay = van:FindFirstChild(BAY_NAME)
		if bay then
			table.insert(bays, bay)
		end
	end
	if #bays == 0 then
		return VanService.isBeside(player)
	end
	return isInAny(player, bays)
end

-- Riders pass through each other: four monkeys do not fit side by side.
function VanService.makeRoom(player: Player, isRiding: boolean)
	local old, new = riders[player], if isRiding then player.Character else nil
	if old == new then
		return
	end
	riders[player] = new
	local _, oldRoot = Characters.getParts(old)
	if old and oldRoot then
		Bodies.setSteady(old, oldRoot, false)
	end
	local _, newRoot = Characters.getParts(new)
	if new and newRoot then
		Bodies.setSteady(new, newRoot, true)
	end
end

-- The riders are let go by the new heist, which gives everyone a new character.
function VanService.leave(leaving: { Player })
	for _, player in leaving do
		local _, root = Characters.getParts(player.Character)
		if root then
			root.Anchored = true -- or they would fall out of a van that only moves on the clients
		end
	end
	Workspace:SetAttribute("LeftAt", Workspace:GetServerTimeNow())
end

Players.PlayerRemoving:Connect(function(player)
	riders[player] = nil
end)

function VanService.reset()
	Workspace:SetAttribute("LeftAt", nil)
end

return VanService
