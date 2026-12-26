--!strict
-- Sprinting with stamina, and crouching. Players ask through the remote "MoveIntent"; the server
-- keeps the stamina and sets the speed.
-- Clients read the player attributes "Stamina" (0 to 1), "Winded" and "Crouching".
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local MovementConfig = require(ReplicatedStorage.Shared.Config.MovementConfig)
local MovementRules = require(ReplicatedStorage.Shared.MovementRules)
local Characters = require(script.Parent.Parent.Characters)
local InjuryService = require(script.Parent.InjuryService)

local REMOTE_NAME = "MoveIntent"
local MOVING_SPEED = 1 -- studs per second; standing still costs no stamina
local BAR_STEPS = 20 -- the bar is sent in steps, not every frame

type Mover = {
	wantsSprint: boolean,
	crouching: boolean,
	stamina: MovementRules.Stamina,
}

local MovementService = {}

local movers: { [Player]: Mover } = {}

local function createMover(): Mover
	return {
		wantsSprint = false,
		crouching = false,
		stamina = { share = 1, winded = false },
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
	mover.stamina = MovementRules.stepStamina(mover.stamina, dt, sprinting, MovementConfig)
	if mover.stamina.winded then
		mover.wantsSprint = false -- press again once recovered
	end

	humanoid.WalkSpeed = MovementRules.getSpeed(mover.crouching, mover.wantsSprint, MovementConfig)
	player:SetAttribute("Stamina", math.round(mover.stamina.share * BAR_STEPS) / BAR_STEPS)
	player:SetAttribute("Winded", mover.stamina.winded)
	player:SetAttribute("Crouching", mover.crouching)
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
