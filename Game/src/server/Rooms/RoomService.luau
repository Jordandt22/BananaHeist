--!strict
-- A server that is a room: one crew, which stays together here from heist to heist. Keeps the room in
-- the directory, so others can find it. HeistService starts the heist, LobbyService knows who is ready.
-- Players leave through the remote "LeaveRoom", between heists.
-- Clients read the workspace attributes "RoomCode", "RoomOpen" (anyone may be sent here) and
-- "RoomLeader" (the UserId of who was here first; after they leave, the next one). RoomCode is empty when
-- there is no code, because the directory could not be reached.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local RoomConfig = require(ReplicatedStorage.Shared.Config.RoomConfig)
local RoomDirectory = require(script.Parent.RoomDirectory)
local RoomRules = require(script.Parent.RoomRules)
local Travel = require(script.Parent.Travel)
local LobbyService = require(script.Parent.Parent.Services.LobbyService)

local STEP_SECONDS = 1
local CLOSE_SECONDS = 10 -- for a renewal that is on its way

local RoomService = {}

local members: { Player } = {} -- in the order they came
local room: Travel.Destination? = nil
local isClosed = false
local isRenewing = false
local hasNews = false

-- The players bring along which room this is.
local function learnRoom(player: Player)
	local _, brought = Travel.readArrival(player)
	if brought and not room then
		room = brought
		Workspace:SetAttribute("RoomCode", brought.Code)
		Workspace:SetAttribute("RoomOpen", brought.Open)
		hasNews = true
	end
end

-- Yields. Returns whether it worked.
local function renew(code: string, current: Travel.Destination): boolean
	local entry: RoomRules.Room = { Id = current.RoomId, Open = current.Open, Count = #members }
	local isListed = entry.Open
		and #members > 0
		and not RoomRules.isFull(entry)
		and Workspace:GetAttribute("HeistState") == "Gathering"
	isRenewing = true
	local ok, err = pcall(RoomDirectory.renew, code, entry, isListed)
	isRenewing = false
	if not ok then
		warn(`Renewing this room failed: {err}`)
	end
	return ok
end

local function keepListed()
	while not isClosed do
		local pause = RoomDirectory.RenewSeconds
		hasNews = false
		if room and room.Code then
			if not renew(room.Code, room) then
				pause = RoomDirectory.RetrySeconds
			end
		end
		local waited = 0
		while not isClosed and not hasNews and waited < pause do
			waited += task.wait(STEP_SECONDS)
		end
	end
end

local function takeOffList()
	isClosed = true
	local deadline = os.clock() + CLOSE_SECONDS
	while isRenewing and os.clock() < deadline do
		task.wait()
	end
	if not (room and room.Code) then
		return
	end
	local entry: RoomRules.Room = { Id = room.RoomId, Open = room.Open, Count = 0 }
	local ok, err = pcall(RoomDirectory.remove, room.Code, entry)
	if not ok then
		warn(`Taking this room off the list failed: {err}`)
	end
end

local function onMembers()
	local leader = members[1]
	Workspace:SetAttribute("RoomLeader", if leader then leader.UserId else nil)
	hasNews = true
end

function RoomService.leave(player: Player)
	local function isBetweenHeists(): boolean
		return Workspace:GetAttribute("HeistState") == "Gathering"
	end
	if isBetweenHeists() and not Travel.isTravelling(player) then
		LobbyService.setReady(player, false)
		Travel.toMenu(player, isBetweenHeists, function(problem)
			warn(`{player.Name} stays in the room: {problem}`)
		end)
	end
end

function RoomService.init()
	if RoomConfig.HasLobby then
		local remote = Instance.new("RemoteEvent")
		remote.Name = "LeaveRoom"
		remote.OnServerEvent:Connect(function(player)
			RoomService.leave(player)
		end)
		remote.Parent = ReplicatedStorage
		if Players.MaxPlayers ~= RoomConfig.Size then
			warn(`Set this place's limit to {RoomConfig.Size} players: it is {Players.MaxPlayers}`)
		end
	end

	local function onPlayer(player: Player)
		table.insert(members, player)
		learnRoom(player)
		onMembers()
	end
	Players.PlayerAdded:Connect(onPlayer)
	for _, player in Players:GetPlayers() do
		onPlayer(player)
	end
	Players.PlayerRemoving:Connect(function(player)
		local index = table.find(members, player)
		if index then
			table.remove(members, index)
			onMembers()
		end
	end)
	Workspace:GetAttributeChangedSignal("HeistState"):Connect(function()
		hasNews = true
	end)
	task.spawn(keepListed)
	game:BindToClose(takeOffList)
end

return RoomService
