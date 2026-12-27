--!strict
-- Banana peels: dropped on the floor behind a player. The first guard who steps on one slips, lies down
-- for a while without losing health, and the peel is gone. Players and customers walk over it.
-- Players ask through the remote "DropPeel", without arguments; the server decides where it lands.
-- Model: ServerStorage.Props.BananaPeel, a Model with a PrimaryPart as high as the whole peel, else a
-- plain yellow cross.
-- Clients read the player attribute "Peels" (how many are left) and models tagged "BananaPeel".
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerStorage = game:GetService("ServerStorage")
local Workspace = game:GetService("Workspace")

local PeelConfig = require(ReplicatedStorage.Shared.Config.PeelConfig)
local Characters = require(script.Parent.Parent.Characters)
local Pickups = require(script.Parent.Parent.Pickups)
local GuardService = require(script.Parent.GuardService)
local InjuryService = require(script.Parent.InjuryService)

local REMOTE_NAME = "DropPeel"
local PEEL_TAG = "BananaPeel"
local PEOPLE_TAGS = { "Guard", "Civilian", "Manager" }
local FLOOR_REACH = 50
local FLAP_SIZE = Vector3.new(0.6, 0.15, 2.2)

local PeelService = {}

local left: { [Player]: number } = {}
local nextDropAt: { [Player]: number } = {}
local peels: { [Model]: BasePart } = {} -- with its middle part

local function setLeft(player: Player, count: number)
	left[player] = count
	player:SetAttribute("Peels", count)
end

local function createPeel(): Model
	local props = ServerStorage:FindFirstChild("Props")
	local template = props and props:FindFirstChild("BananaPeel")
	if template and template:IsA("Model") and template.PrimaryPart then
		return template:Clone()
	end
	local model = Instance.new("Model")
	model:SetAttribute("Placeholder", true)
	for index = 1, 2 do
		local flap = Instance.new("Part")
		flap.Size = FLAP_SIZE
		flap.Color = Color3.fromRGB(255, 214, 64)
		flap.Material = Enum.Material.SmoothPlastic
		flap.CFrame = CFrame.Angles(0, index * math.pi / 2, 0)
		flap.Parent = model
		model.PrimaryPart = flap
	end
	return model
end

-- Walls and floors only.
local function createParams(): RaycastParams
	local people: { Instance } = {}
	for _, tag in PEOPLE_TAGS do
		for _, person in CollectionService:GetTagged(tag) do
			table.insert(people, person)
		end
	end
	for _, player in Players:GetPlayers() do
		if player.Character then
			table.insert(people, player.Character)
		end
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = people
	params.RespectCanCollide = true
	return params
end

-- The floor behind someone, on their side of any wall. Nil off the map.
local function findPlace(root: BasePart): Vector3?
	local params = createParams()
	local back = root.CFrame.LookVector * Vector3.new(-1, 0, -1)
	if back.Magnitude < 0.01 then
		back = Vector3.zAxis
	end
	back = back.Unit
	local wall =
		Workspace:Raycast(root.Position, back * (PeelConfig.DropBack + PeelConfig.WallGap), params)
	local distance = if wall
		then math.max(wall.Distance - PeelConfig.WallGap, 0)
		else PeelConfig.DropBack
	local floor =
		Workspace:Raycast(root.Position + back * distance, Vector3.yAxis * -FLOOR_REACH, params)
	return if floor then floor.Position else nil
end

local function drop(player: Player)
	local count = left[player]
	local now = os.clock()
	if not count or count <= 0 or now < (nextDropAt[player] or 0) then
		return
	end
	local humanoid, root = Characters.getParts(player.Character)
	if
		not (humanoid and root)
		or humanoid.Health <= 0
		or InjuryService.isDown(player)
		or Workspace:GetAttribute("HeistState") ~= "Playing"
	then
		return
	end
	local place = findPlace(root)
	if not place then
		return
	end
	nextDropAt[player] = now + PeelConfig.DropGapSeconds
	setLeft(player, count - 1)
	local peel = createPeel()
	peel.Name = "BananaPeel"
	Pickups.putOnFloor(peel, place)
	peel:AddTag(PEEL_TAG)
	peels[peel] = peel.PrimaryPart :: BasePart
end

local function remove(peel: Model)
	peels[peel] = nil
	peel:Destroy()
end

function PeelService.refill(player: Player)
	setLeft(player, PeelConfig.PeelsPerHeist)
end

-- A clean floor and new peels for everyone (a new heist).
function PeelService.reset()
	for peel in table.clone(peels) do
		remove(peel)
	end
	for _, player in Players:GetPlayers() do
		PeelService.refill(player)
	end
end

function PeelService.init()
	local remote = Instance.new("RemoteEvent")
	remote.Name = REMOTE_NAME
	remote.OnServerEvent:Connect(drop)
	remote.Parent = ReplicatedStorage

	Players.PlayerAdded:Connect(PeelService.refill)
	for _, player in Players:GetPlayers() do
		PeelService.refill(player)
	end
	Players.PlayerRemoving:Connect(function(player)
		left[player] = nil
		nextDropAt[player] = nil
	end)
	RunService.Heartbeat:Connect(function()
		for peel, middle in table.clone(peels) do
			if
				GuardService.slip(
					middle.Position - Vector3.yAxis * middle.Size.Y / 2,
					PeelConfig.StepRadius,
					PeelConfig.StepHeight,
					PeelConfig.SlipSeconds
				)
			then
				remove(peel)
			end
		end
	end)
end

return PeelService
