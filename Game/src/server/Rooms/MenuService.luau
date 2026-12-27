--!strict
-- A server that is the menu: sends its players to a room. The menu has no monkeys.
-- Players ask through the remote "EnterRoom": "Play" (an open room, or a new one), "Private" (a new
-- room for friends) or "Code" with the code they typed. An invitation brings its code along.
-- Clients read the player attributes "EnteringRoom" (true while it is trying) and "RoomProblem":
-- "NotFound", "Full", "Failed" or empty.
-- For the shop's preview clients find a monkey to copy at ReplicatedStorage.ShopMonkey.
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local Workspace = game:GetService("Workspace")

local RoomDirectory = require(script.Parent.RoomDirectory)
local RoomRules = require(script.Parent.RoomRules)
local Travel = require(script.Parent.Travel)

local CODE_TRIES = 4 -- a new code is hardly ever taken
local PLAY_TRIES = 3 -- rooms that turned out to be full
local LEAST_SECONDS = 1.5 -- every try takes this long, so nobody can go through codes fast

type Problem = "NotFound" | Travel.Problem

local MenuService = {}

local entering: { [Player]: number } = {} -- since when
local random = Random.new()

local function stop(player: Player, problem: Problem)
	task.wait(LEAST_SECONDS - (os.clock() - (entering[player] or 0)))
	entering[player] = nil
	player:SetAttribute("EnteringRoom", nil)
	player:SetAttribute("RoomProblem", problem)
end

-- Yields. The code is nil when the directory cannot be reached.
local function createRoom(isOpen: boolean): Travel.Destination
	local new: Travel.Destination = { RoomId = HttpService:GenerateGUID(false), Open = isOpen }
	for _ = 1, CODE_TRIES do
		local code = RoomRules.createCode(random)
		local ok, result = pcall(function()
			return RoomDirectory.add(code, { Id = new.RoomId, Open = isOpen, Count = 0 })
		end)
		if not ok then
			warn(`The new room has no code: {result}`)
			break
		elseif result then
			new.Code = code
			break
		end
	end
	return new
end

local function enterNew(player: Player, isOpen: boolean)
	local room = createRoom(isOpen)
	if not isOpen and not room.Code then
		stop(player, "Failed") -- no friend could follow
		return
	end
	Travel.toRoom(player, room, function(problem)
		stop(player, problem)
	end)
end

local function enterOpen(player: Player, tried: { [string]: boolean }, triesLeft: number)
	local ok, result = pcall(RoomDirectory.listOpen)
	if not ok then
		warn(`The open rooms cannot be read: {result}`)
	end
	local listing = if ok and triesLeft > 0 then RoomRules.pick(result, tried) else nil
	if not listing then
		enterNew(player, true)
		return
	end
	local room = { RoomId = listing.room.Id, Code = listing.code, Open = true }
	Travel.toRoom(player, room, function(problem)
		if problem == "Full" then
			tried[listing.code] = true
			enterOpen(player, tried, triesLeft - 1)
		else
			stop(player, problem)
		end
	end)
end

local function enterByCode(player: Player, typed: unknown)
	local code = RoomRules.cleanCode(typed)
	if not code then
		stop(player, "NotFound")
		return
	end
	local ok, room = pcall(RoomDirectory.find, code)
	if not ok then
		warn(`Looking for a room failed: {room}`)
		stop(player, "Failed")
	elseif not room then
		stop(player, "NotFound")
	elseif RoomRules.isFull(room) then
		stop(player, "Full")
	else
		Travel.toRoom(player, { RoomId = room.Id, Code = code, Open = room.Open }, function(problem)
			stop(player, problem)
		end)
	end
end

function MenuService.enter(player: Player, how: unknown, typed: unknown)
	if entering[player] or (how ~= "Play" and how ~= "Private" and how ~= "Code") then
		return
	end
	entering[player] = os.clock()
	player:SetAttribute("RoomProblem", nil)
	player:SetAttribute("EnteringRoom", true)
	if how == "Play" then
		enterOpen(player, {}, PLAY_TRIES)
	elseif how == "Private" then
		enterNew(player, false)
	else
		enterByCode(player, typed)
	end
end

local function showMonkey()
	local characters = ServerStorage:FindFirstChild("Characters")
	local monkey = characters and characters:FindFirstChild("Monkey")
	if monkey then
		local copy = monkey:Clone()
		copy.Name = "ShopMonkey"
		copy.Parent = ReplicatedStorage
	end
end

function MenuService.init()
	showMonkey()
	local remote = Instance.new("RemoteEvent")
	remote.Name = "EnterRoom"
	remote.OnServerEvent:Connect(MenuService.enter)
	remote.Parent = ReplicatedStorage

	local street = Workspace:FindFirstChildWhichIsA("SpawnLocation", true)
	local function removeMonkey(player: Player)
		if player.Character then
			player.Character:Destroy()
			player.Character = nil
		end
	end
	local function onPlayer(player: Player)
		player.ReplicationFocus = street -- what is behind the menu; without a monkey nothing streams in
		removeMonkey(player) -- for whoever joined before the menu was ready
		player.CharacterAdded:Connect(function()
			task.defer(removeMonkey, player)
		end)
		local isReturning = Travel.readArrival(player)
		local invitation = player:GetJoinData().LaunchData
		if not isReturning and RoomRules.cleanCode(invitation) then
			MenuService.enter(player, "Code", invitation)
		end
	end
	Players.CharacterAutoLoads = false
	Players.PlayerAdded:Connect(onPlayer)
	for _, player in Players:GetPlayers() do
		task.spawn(onPlayer, player)
	end
	Players.PlayerRemoving:Connect(function(player)
		entering[player] = nil
	end)
end

return MenuService
