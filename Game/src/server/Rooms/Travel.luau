--!strict
-- Sends players to another server of this place, and tries again when that fails.
-- Clients read the player attribute "Travelling": "Room", "Menu" or empty.
local Players = game:GetService("Players")
local TeleportService = game:GetService("TeleportService")

local SaveService = require(script.Parent.Parent.Save.SaveService)

local TRIES = 4
local RETRY_SECONDS = 1.5
local FLOODED_SECONDS = 15

export type Problem = "Full" | "Failed"
export type Destination = {
	RoomId: string, -- the room's reserved server
	Code: string?, -- nil when the directory could not be reached
	Open: boolean,
}
type Trip = {
	room: Destination?, -- without one: a public server, which is the menu
	tries: number,
	onFailed: (Problem) -> (),
	isWanted: () -> boolean, -- asked before every try
}

local Travel = {}

local trips: { [Player]: Trip } = {}

local function stop(player: Player)
	trips[player] = nil
	player:SetAttribute("Travelling", nil)
end

local function fail(player: Player, trip: Trip, problem: Problem)
	stop(player)
	trip.onFailed(problem)
end

local function go(player: Player, trip: Trip)
	while trips[player] == trip do
		if player.Parent == nil or not trip.isWanted() then
			stop(player)
			return
		end
		local options = Instance.new("TeleportOptions")
		if trip.room then
			options.ReservedServerId = trip.room.RoomId
		end
		options:SetTeleportData(trip.room or {})
		trip.tries += 1
		local ok, err = pcall(function()
			TeleportService:TeleportAsync(game.PlaceId, { player }, options)
		end)
		if ok then
			return -- on the way; TeleportInitFailed if that goes wrong after all
		end
		warn(`Sending {player.Name} to another server failed ({trip.tries}): {err}`)
		if trip.tries >= TRIES then
			fail(player, trip, "Failed")
			return
		end
		task.wait(RETRY_SECONDS)
	end
end

function Travel.isTravelling(player: Player): boolean
	return trips[player] ~= nil
end

local function begin(player: Player, trip: Trip)
	trips[player] = trip
	player:SetAttribute("Travelling", if trip.room then "Room" else "Menu")
	SaveService.saveSoon(player) -- the next server reads it
	go(player, trip)
end

-- Yields. `onFailed` is called when the player stays here after all.
function Travel.toRoom(player: Player, room: Destination, onFailed: (Problem) -> ())
	begin(player, {
		room = room,
		tries = 0,
		onFailed = onFailed,
		isWanted = function()
			return true
		end,
	})
end

function Travel.toMenu(player: Player, isWanted: () -> boolean, onFailed: (Problem) -> ())
	begin(player, { tries = 0, onFailed = onFailed, isWanted = isWanted })
end

-- Whether a server of ours sent this player here, and to which room.
function Travel.readArrival(player: Player): (boolean, Destination?)
	local data: any = player:GetJoinData().TeleportData
	if type(data) ~= "table" then
		return false, nil
	elseif type(data.RoomId) ~= "string" then
		return true, nil
	end
	return true,
		{
			RoomId = data.RoomId,
			Code = if type(data.Code) == "string" then data.Code else nil,
			Open = data.Open == true,
		}
end

function Travel.init()
	TeleportService.TeleportInitFailed:Connect(
		function(player, result: Enum.TeleportResult, message: string)
			local trip = if player:IsA("Player") then trips[player] else nil
			if not trip or result == Enum.TeleportResult.IsTeleporting then
				return
			end
			warn(`{player.Name} could not leave for another server: {result.Name} {message}`)
			local isFlooded = result == Enum.TeleportResult.Flooded
			if result == Enum.TeleportResult.GameFull then
				fail(player, trip, "Full")
			elseif (isFlooded or result == Enum.TeleportResult.Failure) and trip.tries < TRIES then
				task.wait(if isFlooded then FLOODED_SECONDS else RETRY_SECONDS)
				go(player, trip)
			else
				fail(player, trip, "Failed")
			end
		end
	)
	Players.PlayerRemoving:Connect(function(player)
		trips[player] = nil
	end)
end

return Travel
