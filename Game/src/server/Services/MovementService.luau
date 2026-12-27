--!strict
-- Sprinting with stamina, crouching and rolling. Players ask through the remotes "MoveIntent" and
-- "Roll"; the server keeps the stamina, sets the speed and says when a roll dodges. The player's own
-- client moves them during a roll.
-- Clients read the player attributes "Stamina" (0 to 1), "Winded", "Crouching" and "RolledAt" (server
-- time the last roll started).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local MovementConfig = require(ReplicatedStorage.Shared.Config.MovementConfig)
local MovementRules = require(ReplicatedStorage.Shared.MovementRules)
local Characters = require(script.Parent.Parent.Characters)
local InjuryService = require(script.Parent.InjuryService)

local REMOTE_NAME = "MoveIntent"
local ROLL_LEEWAY = 0.1 -- seconds; messages do not arrive perfectly evenly
local MOVING_SPEED = 1 -- studs per second; standing still costs no stamina
local BAR_STEPS = 20 -- the bar is sent in steps, not every frame

type Mover = {
	wantsSprint: boolean,
	crouching: boolean,
	stamina: MovementRules.Stamina,
	rolledAt: number,
}

local MovementService = {}

local movers: { [Player]: Mover } = {}

local function createMover(): Mover
	return {
		wantsSprint = false,
		crouching = false,
		stamina = { share = 1, winded = false },
		rolledAt = -math.huge,
	}
end

function MovementService.isCrouching(player: Player): boolean
	local mover = movers[player]
	return mover ~= nil and mover.crouching
end

local function step(player: Player, mover: Mover, dt: number)
	local humanoid, root = Characters.getParts(player.Character)
	if not (humanoid and root) then
		return
	end
	if InjuryService.isDown(player) then
		mover.wantsSprint = false
		mover.crouching = false
	end

	local flatSpeed = (root.AssemblyLinearVelocity * Vector3.new(1, 0, 1)).Magnitude
	local sprinting = mover.wantsSprint and flatSpeed > MOVING_SPEED
	if os.clock() - mover.rolledAt >= MovementConfig.RollSeconds then -- the roll itself is paid for
		mover.stamina = MovementRules.stepStamina(mover.stamina, dt, sprinting, MovementConfig)
	end
	if mover.stamina.winded then
		mover.wantsSprint = false -- press again once recovered
	end

	humanoid.WalkSpeed = MovementRules.getSpeed(mover.crouching, mover.wantsSprint, MovementConfig)
	player:SetAttribute("Stamina", math.round(mover.stamina.share * BAR_STEPS) / BAR_STEPS)
	player:SetAttribute("Winded", mover.stamina.winded)
	player:SetAttribute("Crouching", mover.crouching)
end

local function roll(player: Player)
	local mover = movers[player]
	local _, root = Characters.getParts(player.Character)
	if
		not (mover and root and mover.wantsSprint)
		or InjuryService.isDown(player)
		or (root.AssemblyLinearVelocity * Vector3.new(1, 0, 1)).Magnitude <= MOVING_SPEED
	then
		return
	end
	local now = os.clock()
	local sinceLast = now - mover.rolledAt + ROLL_LEEWAY
	if not MovementRules.canRoll(mover.stamina, sinceLast, MovementConfig) then
		return
	end
	mover.rolledAt = now
	mover.stamina = {
		share = mover.stamina.share - MovementConfig.RollStaminaShare,
		winded = false,
	}
	InjuryService.dodge(player, MovementConfig.RollSeconds)
	player:SetAttribute("RolledAt", Workspace:GetServerTimeNow())
end

local function onPlayer(player: Player)
	if movers[player] then
		return
	end
	movers[player] = createMover()
	player.CharacterAdded:Connect(function()
		movers[player] = createMover()
	end)
end

function MovementService.init()
	local remote = Instance.new("RemoteEvent")
	remote.Name = REMOTE_NAME
	remote.OnServerEvent:Connect(function(player, wantsSprint: unknown, wantsCrouch: unknown)
		local mover = movers[player]
		if not mover or type(wantsSprint) ~= "boolean" or type(wantsCrouch) ~= "boolean" then
			return
		end
		mover.crouching = wantsCrouch
		mover.wantsSprint = wantsSprint and not wantsCrouch and not mover.stamina.winded
	end)
	remote.Parent = ReplicatedStorage
	local rollRemote = Instance.new("RemoteEvent")
	rollRemote.Name = "Roll"
	rollRemote.OnServerEvent:Connect(roll)
	rollRemote.Parent = ReplicatedStorage

	Players.PlayerAdded:Connect(onPlayer)
	for _, player in Players:GetPlayers() do
		onPlayer(player)
	end
	Players.PlayerRemoving:Connect(function(player)
		movers[player] = nil
	end)
	RunService.Heartbeat:Connect(function(dt)
		for player, mover in movers do
			step(player, mover, dt)
		end
	end)
end

return MovementService
