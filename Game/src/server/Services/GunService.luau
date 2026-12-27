--!strict
-- The banana gun: everyone gets one, with a few shots per heist. A shot hurts a guard or customer, is
-- heard by the guards nearby and raises a star. Pointing it at the manager makes him put his hands up.
-- The client only says which place it aims at. The server works out what is in the way.
-- Model: ServerStorage.Props.BananaGun (a Tool with a part named Handle), else a plain yellow block.
-- Clients read the player attributes "HoldingWeapon" and "Ammo" (shots left).
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local Workspace = game:GetService("Workspace")

local Aim = require(ReplicatedStorage.Shared.Aim)
local GunConfig = require(ReplicatedStorage.Shared.Config.GunConfig)
local StarConfig = require(ReplicatedStorage.Shared.Config.StarConfig)
local Characters = require(script.Parent.Parent.Characters)
local CivilianService = require(script.Parent.CivilianService)
local GuardService = require(script.Parent.GuardService)
local InjuryService = require(script.Parent.InjuryService)
local ManagerService = require(script.Parent.ManagerService)
local StarService = require(script.Parent.StarService)

local GUN_TAG = "BananaGun"
local GUN_NAME = "Banana gun"
local BLOCK_SIZE = Vector3.new(0.4, 0.5, 1.6)
local RELOAD_LEEWAY = 0.3 -- seconds; messages do not arrive perfectly evenly
local ASSIST_STEP = 0.1 -- seconds between the places a guard was that are checked
local AIM_SECONDS = 0.1 -- messages closer together than this are ignored

local GunService = {}

local nextShotAt: { [Player]: number } = {}
local nextAimAt: { [Player]: number } = {}
local ammo: { [Player]: number } = {}

local function setAmmo(player: Player, shots: number)
	ammo[player] = shots
	player:SetAttribute("Ammo", shots)
end

local function createGun(): Tool
	local props = ServerStorage:FindFirstChild("Props")
	local template = props and props:FindFirstChild("BananaGun")
	local tool: Tool
	if template and template:IsA("Tool") and template:FindFirstChild("Handle") then
		tool = template:Clone()
	else
		tool = Instance.new("Tool")
		tool:SetAttribute("Placeholder", true)
		local handle = Instance.new("Part")
		handle.Name = "Handle"
		handle.Size = BLOCK_SIZE
		handle.Color = Color3.fromRGB(255, 214, 64)
		handle.Material = Enum.Material.SmoothPlastic
		handle.Parent = tool
	end
	for _, part in tool:GetDescendants() do
		if part:IsA("BasePart") then
			part.CanCollide = false
			part.CanQuery = false
			part.CanTouch = false
			part.Massless = true
		end
	end
	tool.Name = GUN_NAME
	tool.CanBeDropped = false
	tool:AddTag(GUN_TAG)
	return tool
end

local function giveGun(player: Player, character: Model)
	player:SetAttribute("HoldingWeapon", nil)
	local gun = createGun()
	gun.Equipped:Connect(function()
		if InjuryService.isDown(player) then
			local humanoid = Characters.getParts(character)
			if humanoid then
				task.defer(humanoid.UnequipTools, humanoid)
			end
			return
		end
		player:SetAttribute("HoldingWeapon", true)
	end)
	gun.Unequipped:Connect(function()
		player:SetAttribute("HoldingWeapon", nil)
	end)
	gun.Parent = player:WaitForChild("Backpack")
end

-- Where the player's shots start, or nil when they cannot use the gun now.
local function getMuzzle(player: Player): Vector3?
	local humanoid, root = Characters.getParts(player.Character)
	if
		humanoid
		and root
		and humanoid.Health > 0
		and player:GetAttribute("HoldingWeapon") == true
		and not InjuryService.isDown(player)
		and Workspace:GetAttribute("HeistState") == "Playing"
	then
		return root.Position + Vector3.yAxis * GunConfig.MuzzleHeight
	end
	return nil
end

-- False when this message comes too early. A message may be early by the leeway, but the next one then
-- has to wait longer, so nobody gets more than one per `seconds` for long.
local function takeTurn(
	turns: { [Player]: number },
	player: Player,
	seconds: number,
	leeway: number
): boolean
	local now = os.clock()
	local due = turns[player] or now
	if now < due - leeway then
		return false
	end
	turns[player] = math.max(now, due) + seconds
	return true
end

-- The guard that a shot went just past, now or a moment ago. Players see a walking guard where he was
-- a little earlier, so without this a third of the shots that look right would miss.
local function findNearMiss(from: Vector3, ending: Vector3): Model?
	local path = ending - from
	if path.Magnitude < 1e-3 then
		return nil
	end
	local best: Model?, bestAlong = nil, math.huge
	for _, guard in CollectionService:GetTagged("Guard") do
		local _, root = Characters.getParts(guard :: Model)
		if not root or guard:GetAttribute("GuardState") == "Down" then
			continue
		end
		for ago = 0, GunConfig.AssistSeconds, ASSIST_STEP do
			local place = root.Position - root.AssemblyLinearVelocity * ago
			local along = (place - from):Dot(path.Unit)
			local passed = (from + path.Unit * along - place).Magnitude
			if
				along > 0
				and along < math.min(path.Magnitude + GunConfig.AssistRadius, bestAlong)
				and passed <= GunConfig.AssistRadius
			then
				local _, hit = Aim.cast(from, place - from, (place - from).Magnitude)
				if hit == nil or hit:IsDescendantOf(guard) then
					best, bestAlong = guard :: Model, along
				end
			end
		end
	end
	return best
end

local function threaten(from: Vector3, point: Vector3)
	local _, hit = Aim.cast(from, point - from, GunConfig.HandsUpRange)
	if Aim.findTagged(hit, "Manager") then
		ManagerService.holdUp(GunConfig.HandsUpSeconds)
	end
end

-- Returns where the shot ended.
local function shoot(from: Vector3, point: Vector3): Vector3
	local ending, hit = Aim.cast(from, point - from, GunConfig.Range)
	local guard = Aim.findTagged(hit, "Guard")
	local civilian = Aim.findTagged(hit, "Civilian")
	if Aim.findTagged(hit, "Manager") then
		ManagerService.holdUp(GunConfig.HandsUpSeconds)
	elseif not civilian then
		guard = guard or findNearMiss(from, ending)
	end
	StarService.raiseTo(StarConfig.ShotStars)
	local knockedOut = false
	if guard then
		knockedOut = GuardService.hurt(guard, GunConfig.Damage, from)
	elseif civilian then
		knockedOut = CivilianService.hurt(civilian, GunConfig.Damage)
	end
	if knockedOut then
		StarService.add()
	end
	GuardService.hear(from, GunConfig.NoiseRange)
	return ending
end

-- For testing: take the gun out or put it away.
function GunService.toggle(player: Player)
	local humanoid = Characters.getParts(player.Character)
	local backpack = player:FindFirstChildOfClass("Backpack")
	local gun = backpack and backpack:FindFirstChild(GUN_NAME)
	if humanoid and gun and gun:IsA("Tool") then
		humanoid:EquipTool(gun)
	elseif humanoid then
		humanoid:UnequipTools()
	end
end

-- For testing: a full gun again.
function GunService.refill(player: Player)
	setAmmo(player, GunConfig.Ammo)
end

-- Every gun put away and full (a new heist).
function GunService.reset()
	for _, player in Players:GetPlayers() do
		local humanoid = Characters.getParts(player.Character)
		if humanoid then
			humanoid:UnequipTools()
		end
		player:SetAttribute("HoldingWeapon", nil)
		setAmmo(player, GunConfig.Ammo)
	end
end

function GunService.init()
	local shotRemote = Instance.new("RemoteEvent")
	shotRemote.Name = "BananaGunShot"
	shotRemote.OnServerEvent:Connect(function(player, point: unknown)
		local muzzle = getMuzzle(player)
		if
			muzzle
			and Aim.isPoint(point)
			and (ammo[player] or 0) > 0
			and takeTurn(nextShotAt, player, GunConfig.ReloadSeconds, RELOAD_LEEWAY)
		then
			setAmmo(player, ammo[player] - 1)
			shotRemote:FireAllClients(player, shoot(muzzle, point :: Vector3))
		end
	end)
	shotRemote.Parent = ReplicatedStorage

	local aimRemote = Instance.new("UnreliableRemoteEvent")
	aimRemote.Name = "BananaGunAim"
	aimRemote.OnServerEvent:Connect(function(player, point: unknown)
		local muzzle = getMuzzle(player)
		if muzzle and Aim.isPoint(point) and takeTurn(nextAimAt, player, AIM_SECONDS, 0) then
			threaten(muzzle, point :: Vector3)
		end
	end)
	aimRemote.Parent = ReplicatedStorage

	local function onPlayer(player: Player)
		setAmmo(player, GunConfig.Ammo)
		player.CharacterAdded:Connect(function(character)
			giveGun(player, character)
		end)
		if player.Character then
			giveGun(player, player.Character)
		end
	end
	Players.PlayerAdded:Connect(onPlayer)
	for _, player in Players:GetPlayers() do
		task.spawn(onPlayer, player)
	end
	Players.PlayerRemoving:Connect(function(player)
		nextShotAt[player] = nil
		nextAimAt[player] = nil
		ammo[player] = nil
	end)
end

return GunService
