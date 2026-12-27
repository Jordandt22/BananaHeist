--!strict
-- The banana gun: everyone gets one, with a few shots per heist. A shot hurts a guard or customer, is
-- heard by the guards nearby and raises a star. It breaks glass and goes no further. Pointing it at the
-- manager makes him put his hands up; pointing the bazooka at him does too.
-- The client only says which place it aims at. The server works out what is in the way.
-- Model: ServerStorage.Props.BananaGun (a Tool with a part named Handle), else a plain yellow block.
-- Clients read the player attributes "Ammo" (shots in the gun), "SpareAmmo" and "ReloadedAt" (server time a reload will be done, only during one). They ask for a reload through the
-- remote "ReloadGun"; it goes on with the gun put away, but not while down.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local Workspace = game:GetService("Workspace")

local Aim = require(ReplicatedStorage.Shared.Aim)
local Cosmetics = require(ReplicatedStorage.Shared.Cosmetics)
local GunConfig = require(ReplicatedStorage.Shared.Config.GunConfig)
local StarConfig = require(ReplicatedStorage.Shared.Config.StarConfig)
local Characters = require(script.Parent.Parent.Characters)
local Weapons = require(script.Parent.Parent.Weapons)
local BreakService = require(script.Parent.BreakService)
local CivilianService = require(script.Parent.CivilianService)
local GuardService = require(script.Parent.GuardService)
local InjuryService = require(script.Parent.InjuryService)
local MagazineRules = require(script.Parent.MagazineRules)
local ManagerService = require(script.Parent.ManagerService)
local ShopService = require(script.Parent.ShopService)
local StarService = require(script.Parent.StarService)

local GUN_TAG = "BananaGun"
local GUN_NAME = "Banana gun"
local BLOCK_SIZE = Vector3.new(0.4, 0.5, 1.6)
local SHOT_LEEWAY = 0.3 -- seconds; messages do not arrive perfectly evenly
local ASSIST_STEP = 0.1 -- seconds between the places a guard was that are checked
local AIM_SECONDS = 0.1 -- messages closer together than this are ignored

local GunService = {}

local nextShotAt: { [Player]: number } = {}
local nextAimAt: { [Player]: number } = {}
local ammo: { [Player]: number } = {}
local spare: { [Player]: number } = {}
local reloads: { [Player]: thread } = {} -- players who are reloading

local function setAmmo(player: Player, shots: number, spareShots: number)
	ammo[player], spare[player] = shots, spareShots
	player:SetAttribute("Ammo", shots)
	player:SetAttribute("SpareAmmo", spareShots)
end

local function stopReload(player: Player)
	local reload = reloads[player]
	if reload then
		reloads[player] = nil
		task.cancel(reload)
		player:SetAttribute("ReloadedAt", nil)
	end
end

local function fill(player: Player)
	stopReload(player)
	setAmmo(player, GunConfig.MagazineSize, GunConfig.MagazineSize * (GunConfig.Magazines - 1))
end

local function reload(player: Player)
	local size = GunConfig.MagazineSize
	if
		reloads[player]
		or InjuryService.isDown(player)
		or Workspace:GetAttribute("HeistState") ~= "Playing"
		or not MagazineRules.canReload(ammo[player] or 0, spare[player] or 0, size)
	then
		return
	end
	player:SetAttribute("ReloadedAt", Workspace:GetServerTimeNow() + GunConfig.ReloadSeconds)
	reloads[player] = task.delay(GunConfig.ReloadSeconds, function()
		reloads[player] = nil
		setAmmo(player, MagazineRules.reload(ammo[player], spare[player], size))
		player:SetAttribute("ReloadedAt", nil)
	end)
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
	Weapons.prepare(tool, GUN_NAME, GUN_TAG)
	return tool
end

local function giveGun(player: Player, character: Model)
	player:SetAttribute("HoldingWeapon", nil)
	local gun = createGun()
	Weapons.give(player, character, gun)
	Cosmetics.paintGun(gun, ShopService.getWorn(player, "GunSkin"))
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
		knockedOut = CivilianService.hurt(civilian, GunConfig.Damage, from)
	end
	if knockedOut then
		StarService.add()
	end
	local glass = BreakService.findGlass(hit)
	if glass then
		-- When the ball that everyone sees gets there, also if it hurt a guard on the way.
		local seconds = (ending - from).Magnitude / GunConfig.BallSpeed
		task.delay(seconds, BreakService.shoot, glass, from, ending)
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
	fill(player)
end

-- Every gun put away and full (a new heist).
function GunService.reset()
	for _, player in Players:GetPlayers() do
		local humanoid = Characters.getParts(player.Character)
		if humanoid then
			humanoid:UnequipTools()
		end
		player:SetAttribute("HoldingWeapon", nil)
		fill(player)
	end
end

function GunService.init()
	local shotRemote = Instance.new("RemoteEvent")
	shotRemote.Name = "BananaGunShot"
	shotRemote.OnServerEvent:Connect(function(player, point: unknown)
		local muzzle = Weapons.getMuzzle(player, GUN_TAG)
		if
			muzzle
			and Aim.isPoint(point)
			and (ammo[player] or 0) > 0
			and not reloads[player]
			and Weapons.takeTurn(nextShotAt, player, GunConfig.ShotSeconds, SHOT_LEEWAY)
		then
			setAmmo(player, ammo[player] - 1, spare[player])
			shotRemote:FireAllClients(player, shoot(muzzle, point :: Vector3))
		end
	end)
	shotRemote.Parent = ReplicatedStorage

	local aimRemote = Instance.new("UnreliableRemoteEvent")
	aimRemote.Name = "BananaGunAim"
	aimRemote.OnServerEvent:Connect(function(player, point: unknown)
		local muzzle = Weapons.getMuzzle(player)
		if
			muzzle
			and Aim.isPoint(point)
			and Weapons.takeTurn(nextAimAt, player, AIM_SECONDS, 0)
		then
			threaten(muzzle, point :: Vector3)
		end
	end)
	aimRemote.Parent = ReplicatedStorage

	local reloadRemote = Instance.new("RemoteEvent")
	reloadRemote.Name = "ReloadGun"
	reloadRemote.OnServerEvent:Connect(reload)
	reloadRemote.Parent = ReplicatedStorage
	ShopService.Changed:Connect(function(player: Player)
		local gun = Weapons.find(player, GUN_TAG)
		if gun then
			Cosmetics.paintGun(gun, ShopService.getWorn(player, "GunSkin"))
		end
	end)
	InjuryService.Changed:Connect(function()
		for player in table.clone(reloads) do
			if InjuryService.isDown(player) then
				stopReload(player)
			end
		end
	end)

	local function onPlayer(player: Player)
		fill(player)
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
		stopReload(player)
		ammo[player], spare[player] = nil, nil
	end)
end

return GunService
