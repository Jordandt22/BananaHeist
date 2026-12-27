--!strict
-- Which part of the game it is, from what the server publishes.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local RoomConfig = require(ReplicatedStorage.Shared.Config.RoomConfig)

local Phase = {}

-- The menu, before you are in a room.
function Phase.isMenu(): boolean
	return Workspace:GetAttribute("HeistState") == "Menu"
end

-- The crew gathers, before the heist.
function Phase.isGathering(): boolean
	return Workspace:GetAttribute("HeistState") == "Gathering"
end

function Phase.isPlaying(): boolean
	return Workspace:GetAttribute("HeistState") == "Playing"
end

-- When the room's panel is on screen in place of the heist's UI.
function Phase.isInRoom(): boolean
	return RoomConfig.HasLobby and Phase.isGathering()
end

function Phase.canShop(): boolean
	return Phase.isMenu() or Phase.isGathering()
end

-- When your health, your toolbar and the controls are on screen.
function Phase.isActive(): boolean
	return Phase.isPlaying() or (Phase.isGathering() and not RoomConfig.HasLobby)
end

return Phase
