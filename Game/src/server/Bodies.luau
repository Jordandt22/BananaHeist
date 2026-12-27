--!strict
-- Makes people fall over and stands them up again. Also keeps customers and the manager from
-- blocking each other and the guards. Guards do bump into each other, or two of them could run as one.
-- Players bump into each other too, except into someone who has to stay in place.
local PhysicsService = game:GetService("PhysicsService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local RagdollConfig = require(ReplicatedStorage.Shared.Config.RagdollConfig)
local Characters = require(script.Parent.Characters)
local Ragdoll = require(script.Parent.Ragdoll)

local DOWN_GROUP = "Down" -- touches only the map, so a body never blocks a doorway
local GUARD_GROUP = "Guard"
local PLAYER_GROUP = "Player"
local STEADY_GROUP = "Steady" -- players who pass through other players
local BYSTANDER_GROUP = "Bystander" -- walk through each other and guards, not through players or walls

PhysicsService:RegisterCollisionGroup(DOWN_GROUP)
PhysicsService:CollisionGroupSetCollidable(DOWN_GROUP, DOWN_GROUP, false)
PhysicsService:RegisterCollisionGroup(GUARD_GROUP)
PhysicsService:CollisionGroupSetCollidable(GUARD_GROUP, DOWN_GROUP, false)
PhysicsService:RegisterCollisionGroup(PLAYER_GROUP)
PhysicsService:CollisionGroupSetCollidable(PLAYER_GROUP, DOWN_GROUP, false)
PhysicsService:RegisterCollisionGroup(STEADY_GROUP)
PhysicsService:CollisionGroupSetCollidable(STEADY_GROUP, DOWN_GROUP, false)
PhysicsService:CollisionGroupSetCollidable(STEADY_GROUP, PLAYER_GROUP, false)
PhysicsService:CollisionGroupSetCollidable(STEADY_GROUP, STEADY_GROUP, false)
PhysicsService:RegisterCollisionGroup(BYSTANDER_GROUP)
PhysicsService:CollisionGroupSetCollidable(BYSTANDER_GROUP, BYSTANDER_GROUP, false)
PhysicsService:CollisionGroupSetCollidable(BYSTANDER_GROUP, GUARD_GROUP, false)
PhysicsService:CollisionGroupSetCollidable(BYSTANDER_GROUP, DOWN_GROUP, false)

local Bodies = {}

local function setCollisionGroup(character: Model, group: string)
	for _, part in character:GetDescendants() do
		if part:IsA("BasePart") then
			part.CollisionGroup = group
		end
	end
end

function Bodies.markPlayer(model: Model)
	setCollisionGroup(model, PLAYER_GROUP)
end

function Bodies.markGuard(model: Model)
	setCollisionGroup(model, GUARD_GROUP)
end

-- For customers and the manager.
function Bodies.markBystander(model: Model)
	setCollisionGroup(model, BYSTANDER_GROUP)
end

-- How far the middle of the body is above the floor, so a big belly does not sink in.
local function getLyingHeight(character: Model, root: BasePart): number
	local torso = character:FindFirstChild("UpperTorso")
	local depth = if torso and torso:IsA("BasePart") then torso.Size.Z / 2 else 0
	return math.max(root.Size.Z, depth)
end

-- Upright, facing the same way.
function Bodies.getStanding(root: BasePart): CFrame
	local _, yaw = root.CFrame:ToOrientation()
	return CFrame.new(root.Position) * CFrame.Angles(0, yaw, 0)
end

local GROUP_BEFORE = "GroupBefore" -- attribute on the root part of someone who lies down

-- While steady, other players walk through this one instead of pushing. Also ends for someone who just
-- went down.
function Bodies.setSteady(character: Model, root: BasePart, steady: boolean)
	if steady then
		setCollisionGroup(character, STEADY_GROUP)
	elseif root.CollisionGroup == STEADY_GROUP then
		setCollisionGroup(character, PLAYER_GROUP)
	elseif root:GetAttribute(GROUP_BEFORE) == STEADY_GROUP then
		root:SetAttribute(GROUP_BEFORE, PLAYER_GROUP)
	end
end

-- On their back on the floor below, even when hit in mid-jump.
local function layFlat(character: Model, root: BasePart, standing: CFrame)
	local floor = Characters.findFloor(standing.Position, character) or standing.Position
	root.CFrame = CFrame.new(floor + Vector3.yAxis * getLyingHeight(character, root))
		* standing.Rotation
		* CFrame.Angles(math.pi / 2, 0, 0)
end

-- They go limp and fall away from the place `from`, or backwards without one. Someone who slips falls
-- with their feet first. A model that cannot go limp is laid flat.
function Bodies.layDown(
	humanoid: Humanoid,
	root: BasePart,
	standing: CFrame,
	from: Vector3?,
	slips: boolean?
)
	local character = humanoid.Parent :: Model
	if root.CollisionGroup ~= DOWN_GROUP then
		root:SetAttribute(GROUP_BEFORE, root.CollisionGroup)
	end
	setCollisionGroup(character, DOWN_GROUP)
	humanoid.PlatformStand = true

	local away = if from then (standing.Position - from) * Vector3.new(1, 0, 1) else Vector3.zero
	away = if away.Magnitude > 0.1 then away.Unit else -standing.LookVector
	local isFalling = Ragdoll.fall(character, root, away, slips == true, function()
		if (root.Position - standing.Position).Magnitude > RagdollConfig.MostSlide then
			Ragdoll.recover(character, root) -- through the floor, or thrown away by something
			layFlat(character, root, standing)
		end
	end)
	if not isFalling then
		root.Anchored = true -- also stops a player's own client from moving it
		layFlat(character, root, standing)
	end
end

-- Upright where the body lies now, but not in or behind a wall or furniture.
local function findPlaceToStand(humanoid: Humanoid, root: BasePart, before: CFrame): CFrame
	local aside = (root.Position - before.Position) * Vector3.new(1, 0, 1)
	if aside.Magnitude < 0.1 then
		return before
	end
	local params = RaycastParams.new()
	params.CollisionGroup = DOWN_GROUP -- only the map
	params.RespectCanCollide = true
	-- A narrow box, because one that already touches a wall does not see it.
	local width = math.min(root.Size.X, root.Size.Z) * 0.9
	local margin = (math.max(root.Size.X, root.Size.Z) - width) / 2
	local box = Vector3.new(width, root.Size.Y, width)
	local reach = aside.Unit * (aside.Magnitude + margin)
	local hit = Workspace:Blockcast(CFrame.new(before.Position), box, reach, params)
	local free = if hit then math.max(hit.Distance - margin, 0) else aside.Magnitude
	local place = before.Position + aside.Unit * math.min(free, aside.Magnitude)
	local floor = Characters.findFloor(place, humanoid.Parent :: Model)
	if not floor then
		return before
	end
	return CFrame.new(floor + Vector3.yAxis * (humanoid.HipHeight + root.Size.Y / 2))
		* before.Rotation
end

-- `standing` is where they stood before they fell.
function Bodies.standUp(humanoid: Humanoid, root: BasePart, standing: CFrame)
	local character = humanoid.Parent :: Model
	local place = findPlaceToStand(humanoid, root, standing)
	Ragdoll.recover(character, root)
	root.CFrame = place
	local group = root:GetAttribute(GROUP_BEFORE)
	setCollisionGroup(character, if type(group) == "string" then group else "Default")
	root:SetAttribute(GROUP_BEFORE, nil)
	humanoid.PlatformStand = false
	root.Anchored = false
	if root:IsDescendantOf(Workspace) then
		root.AssemblyLinearVelocity = Vector3.zero
		-- Lying down took this from the player. Anyone else is the server's.
		root:SetNetworkOwner(Players:GetPlayerFromCharacter(character))
	end
end

return Bodies
