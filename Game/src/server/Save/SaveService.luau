--!strict
-- Keeps every player's progress between visits. This is the only place that talks to the data store;
-- other code reads SaveService.get and changes it with SaveService.change.
-- Saves every now and then, when asked, when a player leaves and when the server closes.
-- Clients read the player attribute "SaveState": Loading, Ready, or Off when this visit is not saved
-- (the store is down, or the save is open elsewhere). The save itself is then left as it was.
-- Studio has a store of its own, so tests never touch real progress.
local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Profile = require(script.Parent.Profile)
local SaveRules = require(script.Parent.SaveRules)

local STORE_NAME = "PlayerSaves" -- never rename: that loses everyone's progress
local STUDIO_STORE_NAME = "PlayerSaves_Studio"
local LEASE_SECONDS = 90
local SAVE_SECONDS = 30 -- well below the lease, because saving also renews it
local LOCKED_SECONDS = 5
local LOCKED_TRIES = 23 -- together longer than the lease, so a crashed server does not shut anyone out
local FAILED_TRIES = 4
local CLOSE_SECONDS = 25 -- Roblox gives a closing server 30
local STUDIO_CLOSE_SECONDS = 3

type State = "Loading" | "Ready" | "Off"
type Change = (data: SaveRules.Data) -> ()

local SaveService = {}

local profiles: { [Player]: Profile.Profile } = {}
local waiting: { [Player]: { Change } } = {} -- changes to make once loaded; gone when the player leaves
local busy = 0 -- saves being opened or closed, which a closing server waits for
local isStudio = RunService:IsStudio()

local function setState(player: Player, state: State)
	player:SetAttribute("SaveState", state)
end

local function turnOff(player: Player, reason: string?)
	warn(`{player.Name} plays without saving: {reason}`)
	setState(player, "Off")
end

local function close(profile: Profile.Profile)
	busy += 1
	profile:write(true)
	busy -= 1
end

-- What is saved about this player, to read. Nil while loading and when nothing is saved.
function SaveService.get(player: Player): SaveRules.Data?
	local profile = profiles[player]
	return if profile and profile.isOpen then profile.data else nil
end

-- Saves now, for something the player should not lose. Does not yield.
function SaveService.saveSoon(player: Player)
	local profile = profiles[player]
	if profile and profile.isOpen then
		task.spawn(function()
			profile:write(false)
			if not profile.isOpen and profiles[player] == profile then
				profiles[player] = nil
				turnOff(player, "another server has it open")
			end
		end)
	end
end

-- Changes the save now, or as soon as it has loaded, also when the player has left by then. `change`
-- must not yield. Written with the next save; ask for saveSoon when it matters. Returns false when
-- nothing is saved for this player.
function SaveService.change(player: Player, change: Change): boolean
	local data = SaveService.get(player)
	if data then
		change(data)
	elseif waiting[player] then
		table.insert(waiting[player], change)
	else
		return false
	end
	return true
end

local function load(player: Player, store: Profile.Store)
	setState(player, "Loading")
	local changes: { Change } = {}
	waiting[player] = changes
	busy += 1
	local profile, problem = Profile.open({
		store = store,
		key = `Player_{player.UserId}`,
		userId = player.UserId,
		studio = isStudio,
		leaseSeconds = LEASE_SECONDS,
		lockedTries = LOCKED_TRIES,
		lockedSeconds = LOCKED_SECONDS,
		failedTries = FAILED_TRIES,
		isWanted = function()
			return waiting[player] == changes or #changes > 0
		end,
	})
	busy -= 1
	if profile then
		for _, change in changes do
			change(profile.data)
		end
	end
	if waiting[player] ~= changes then
		if profile then
			close(profile)
		end
		return
	end
	waiting[player] = nil
	if not profile then
		turnOff(player, problem)
		return
	end
	profiles[player] = profile
	setState(player, "Ready")
	if #changes > 0 then
		SaveService.saveSoon(player)
	end

	task.wait(math.random() * SAVE_SECONDS) -- so players do not all save at once
	while profiles[player] == profile do
		SaveService.saveSoon(player)
		task.wait(SAVE_SECONDS)
	end
end

local function onLeaving(player: Player)
	local profile = profiles[player]
	profiles[player] = nil
	waiting[player] = nil
	if profile then
		close(profile)
	end
end

local function getStore(): Profile.Store
	-- An unpublished place has no data stores: that gives an error here.
	local ok, result = pcall(function(): any
		local name = if isStudio then STUDIO_STORE_NAME else STORE_NAME
		return DataStoreService:GetDataStore(name)
	end)
	if ok then
		return result
	end
	local store = {}
	function store.UpdateAsync()
		error(result)
	end
	return store :: any
end

function SaveService.init()
	local store = getStore()
	Players.PlayerAdded:Connect(function(player)
		load(player, store)
	end)
	for _, player in Players:GetPlayers() do
		task.spawn(load, player, store)
	end
	Players.PlayerRemoving:Connect(onLeaving)
	game:BindToClose(function()
		table.clear(waiting) -- what is still loading closes again
		for player in table.clone(profiles) do
			task.spawn(onLeaving, player)
		end
		local deadline = os.clock() + if isStudio then STUDIO_CLOSE_SECONDS else CLOSE_SECONDS
		while busy > 0 and os.clock() < deadline do
			task.wait(0.1)
		end
	end)
end

return SaveService
