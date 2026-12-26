--!strict
-- Gives each player their own bandana colour, kept until they leave.
-- Clients read the player attribute "BandanaColor".
-- The monkey's bandana is a MeshPart named "Bandana" whose SurfaceAppearance is tinted.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local BandanaConfig = require(ReplicatedStorage.Shared.Config.BandanaConfig)
local BandanaRules = require(script.Parent.BandanaRules)

local BandanaService = {}

local colorIndex: { [Player]: number } = {}

local function dye(character: Model, color: Color3)
	local bandana = character:WaitForChild("Bandana", 10)
	local surface = bandana and bandana:FindFirstChildOfClass("SurfaceAppearance")
	if surface then
		surface.Color = color
	end
end

local function onPlayer(player: Player)
	if colorIndex[player] then
		return
	end
	local taken = {}
	for _, index in colorIndex do
		table.insert(taken, index)
	end
	local index = BandanaRules.pick(taken, #BandanaConfig.Colors)
	local color = BandanaConfig.Colors[index]
	colorIndex[player] = index
	player:SetAttribute("BandanaColor", color)

	player.CharacterAdded:Connect(function(character)
		dye(character, color)
	end)
	if player.Character then
		task.spawn(dye, player.Character, color)
	end
end

function BandanaService.init()
	Players.PlayerAdded:Connect(onPlayer)
	for _, player in Players:GetPlayers() do
		onPlayer(player)
	end
	Players.PlayerRemoving:Connect(function(player)
		colorIndex[player] = nil
	end)
end

return BandanaService
