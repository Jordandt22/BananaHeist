--!strict
-- Whether this server is the menu or a room. A room is a reserved server of the same place; every other
-- server is the menu.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local RoomConfig = require(ReplicatedStorage.Shared.Config.RoomConfig)
local Travel = require(script.Parent.Travel)

export type Kind = "Menu" | "Room"

local ServerKind = {}

-- In Studio it waits for the first player, because a test server does not know what it is.
function ServerKind.find(): Kind
	if not RoomConfig.HasLobby then
		return "Room"
	elseif RunService:IsStudio() then
		local first = Players:GetPlayers()[1] or Players.PlayerAdded:Wait()
		local _, room = Travel.readArrival(first)
		return if room then "Room" else "Menu"
	end
	return if game.PrivateServerId ~= "" and game.PrivateServerOwnerId == 0 then "Room" else "Menu"
end

return ServerKind
