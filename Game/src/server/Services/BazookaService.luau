--!strict
-- The banana bazooka: whoever bought it has it every heist, with a few rockets. A rocket flies to where
-- it is aimed and blows up there: everything breakable near breaks, every guard and customer near is
-- knocked out, and the stars go straight up. Players are not hurt; the manager only puts his hands up.
-- The client only says which place it aims at. The server works out what is in the way.
-- Model: ServerStorage.Props.BananaBazooka, a Tool with the parts "Handle" and "Rocket" (hidden while none
-- is loaded) and in the Handle the Attachment "Muzzle", which looks ahead. Else plain blocks.
-- Clients read the player attribute "Rockets": how many are left, or empty for who owns no bazooka. The
-- remote "BazookaShot" tells them who fired, where the rocket starts and where it ends.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local Aim = require(ReplicatedStorage.Shared.Aim)
local BazookaConfig = require(ReplicatedStorage.Shared.Config.BazookaConfig)
local GunConfig = require(ReplicatedStorage.Shared.Config.GunConfig)
local StarConfig = require(ReplicatedStorage.Shared.Config.StarConfig)
local Characters = require(script.Parent.Parent.Characters)
local Weapons = require(script.Parent.Parent.Weapons)
local BreakService = require(script.Parent.BreakService)
local CivilianService = require(script.Parent.CivilianService)
local GuardService = require(script.Parent.GuardService)
local ManagerService = require(script.Parent.ManagerService)
local ShopService = require(script.Parent.ShopService)
local StarService = require(script.Parent.StarService)

local ITEM = "BananaBazooka" -- in ShopConfig
local BAZOOKA_TAG = "Bazooka"
local BAZOOKA_NAME = "Banana bazooka"
local SHOT_LEEWAY = 0.3 -- seconds; messages do not arrive perfectly evenly
-- The stand-in, in studs. The hand holds it below the tube, near its front.
local TUBE_SIZE = Vector3.new(0.5, 0.5, 3.4)
local ROCKET_SIZE = Vector3.new(0.4, 0.4, 1.4)
local GRIP = Vector3.new(0, -0.41, -1.01)

local BazookaService = {}

local rockets: { [Player]: number } = {} -- of who owns one
local leftBehind: { [number]: number } = {} -- by UserId: rejoining gives no new rockets in the same heist
local nextShotAt: { [Player]: number } = {}

local function createStandIn(): Tool
	local tool = Instance.new("Tool")
	tool:SetAttribute("Placeholder", true)
	tool.Grip = CFrame.new(GRIP)
	local handle = Instance.new("Part")
	handle.Name = "Handle"
	handle.Size = TUBE_SIZE
	handle.Color = Color3.fromRGB(255, 184, 28)
	handle.Material = Enum.Material.SmoothPlastic
	handle.Parent = tool
	local muzzle = Instance.new("Attachment")
	muzzle.Name = "Muzzle"
	muzzle.Position = Vector3.zAxis * -TUBE_SIZE.Z / 2
	muzzle.Parent = handle
	local rocket = Instance.new("Part")
	rocket.Name = "Rocket"
	rocket.Size = ROCKET_SIZE
	rocket.Color = Color3.fromRGB(255, 230, 80)
	rocket.Material = Enum.Material.SmoothPlastic
	rocket.CFrame = handle.CFrame * CFrame.new(0, 0, -(TUBE_SIZE.Z + ROCKET_SIZE.Z) / 2)
	rocket.Parent = tool
	local weld = Instance.new("WeldConstraint")
	weld.Part0 = handle
	weld.Part1 = rocket
	weld.Parent = rocket
	return tool
end

local function createBazooka(): Tool
	local props = ServerStorage:FindFirstChild("Props")
	local template = props and props:FindFirstChild("BananaBazooka")
	local tool = if template
			and template:IsA("Tool")
			and template:FindFirstChild("Handle")
		then template:Clone()
		else createStandIn()
	for _, part in tool:GetDescendants() do
		if part:IsA("BasePart") then
			part.Anchored = false
		end
	end
	Weapons.prepare(tool, BAZOOKA_NAME, BAZOOKA_TAG)
	return tool
end

-- Shows or hides the rocket in the tube.
local function setLoaded(player: Player, loaded: boolean)
	local bazooka = Weapons.find(player, BAZOOKA_TAG)
	local rocket = bazooka and bazooka:FindFirstChild("Rocket")
	if rocket and rocket:IsA("BasePart") then
		rocket.Transparency = if loaded then 0 else 1
	end
end

local function setRockets(player: Player, count: number?)
	rockets[player] = count
	player:SetAttribute("Rockets", count)
end

-- Gives whoever owns a bazooka theirs, if they do not have it already, and takes it from who does not.
local function update(player: Player)
	if not player.Character then
		return -- the menu has none, and no backpack either
	end
	player:WaitForChild("Backpack") -- before looking, or two calls at once would each give one
	local owns = ShopService.owns(player, ITEM)
	if owns ~= (rockets[player] ~= nil) then
		local count = leftBehind[player.UserId] or BazookaConfig.Rockets
		setRockets(player, if owns then count else nil)
	end
	local bazooka = Weapons.find(player, BAZOOKA_TAG)
	local character = player.Character
	if bazooka and not owns then
		bazooka:Destroy()
	elseif owns and not bazooka and character then
		Weapons.give(player, character, createBazooka())
		setLoaded(player, rockets[player] > 0)
	end
end

local function isNear(model: Instance, place: Vector3): boolean
	local _, root = Characters.getParts(model :: Model)
	return root ~= nil and (root.Position - place).Magnitude <= BazookaConfig.BlastRadius
end

local function blowUp(place: Vector3)
	BreakService.blast(place, BazookaConfig.BlastRadius)
	for _, guard in CollectionService:GetTagged("Guard") do
		if isNear(guard, place) then
			GuardService.hurt(guard :: Model, BazookaConfig.Damage, place)
		end
	end
	for _, civilian in CollectionService:GetTagged("Civilian") do
		if isNear(civilian, place) then
			CivilianService.hurt(civilian :: Model, BazookaConfig.Damage, place)
		end
	end
	for _, manager in CollectionService:GetTagged("Manager") do
		if isNear(manager, place) then
			ManagerService.holdUp(GunConfig.HandsUpSeconds)
		end
	end
end

-- Returns where the rocket ends.
local function shoot(player: Player, from: Vector3, point: Vector3): Vector3
	setRockets(player, rockets[player] - 1)
	setLoaded(player, false)
	task.delay(BazookaConfig.ShotSeconds, function()
		setLoaded(player, (rockets[player] or 0) > 0)
	end)
	StarService.raiseTo(StarConfig.BazookaStars)
	GuardService.hear(from, BazookaConfig.NoiseRange)
	local ending = Aim.cast(from, point - from, BazookaConfig.Range)
	task.delay((ending - from).Magnitude / BazookaConfig.RocketSpeed, blowUp, ending)
	return ending
end

-- For testing, and for a new heist.
function BazookaService.refill(player: Player)
	if rockets[player] then
		setRockets(player, BazookaConfig.Rockets)
		setLoaded(player, true)
	end
end

function BazookaService.reset()
	table.clear(leftBehind)
	for _, player in Players:GetPlayers() do
		BazookaService.refill(player)
	end
end

function BazookaService.init()
	local remote = Instance.new("RemoteEvent")
	remote.Name = "BazookaShot"
	remote.OnServerEvent:Connect(function(player, point: unknown)
		local muzzle = Weapons.getMuzzle(player, BAZOOKA_TAG)
		if
			muzzle
			and Aim.isPoint(point)
			and (rockets[player] or 0) > 0
			and Weapons.takeTurn(nextShotAt, player, BazookaConfig.ShotSeconds, SHOT_LEEWAY)
		then
			remote:FireAllClients(player, muzzle, shoot(player, muzzle, point :: Vector3))
		end
	end)
	remote.Parent = ReplicatedStorage

	ShopService.Changed:Connect(update)
	local function onPlayer(player: Player)
		player.CharacterAdded:Connect(function()
			update(player)
		end)
		update(player)
	end
	Players.PlayerAdded:Connect(onPlayer)
	for _, player in Players:GetPlayers() do
		task.spawn(onPlayer, player)
	end
	Players.PlayerRemoving:Connect(function(player)
		leftBehind[player.UserId] = rockets[player]
		rockets[player], nextShotAt[player] = nil, nil
	end)
end

return BazookaService
