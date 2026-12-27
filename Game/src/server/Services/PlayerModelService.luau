--!strict
-- Makes everyone play as the monkey stored in ServerStorage.Characters, so there is one copy to update.
local Players = game:GetService("Players")
local ServerStorage = game:GetService("ServerStorage")
local StarterPlayer = game:GetService("StarterPlayer")

local Bodies = require(script.Parent.Parent.Bodies)

local FOLDER = "Characters"
local MODEL = "Monkey"
local STARTER_NAME = "StarterCharacter" -- the name Roblox looks for

local PlayerModelService = {}

function PlayerModelService.init()
	local folder = ServerStorage:FindFirstChild(FOLDER)
	local model = folder and folder:FindFirstChild(MODEL)
	if not (model and model:IsA("Model")) then
		warn(`No {FOLDER}.{MODEL} in ServerStorage: players keep their own avatars`)
		return
	end
	local starter = model:Clone()
	starter.Name = STARTER_NAME
	Bodies.markPlayer(starter)
	starter.Parent = StarterPlayer

	-- Anyone who joined before this ran already has their own avatar.
	for _, player in Players:GetPlayers() do
		if player.Character then
			task.spawn(player.LoadCharacterAsync, player)
		end
	end
end

return PlayerModelService
