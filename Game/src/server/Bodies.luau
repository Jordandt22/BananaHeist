--!strict
-- Lays people flat on their back and stands them up again. Also keeps customers and the manager from
-- blocking each other and the guards. Guards do bump into each other, or two of them could run as one.
-- Players bump into each other too, except into someone who has to stay in place.
local PhysicsService = game:GetService("PhysicsService")

local Characters = require(script.Parent.Characters)

local DOWN_GROUP = "Down" -- touches nothing, so a body never blocks a doorway
local GUARD_GROUP = "Guard"
local PLAYER_GROUP = "Player"
local STEADY_GROUP = "Steady" -- a player whom other players cannot push away
local BYSTANDER_GROUP = "Bystander" -- walk through each other and guards, not through players or walls

PhysicsService:RegisterCollisionGroup(DOWN_GROUP)
PhysicsService:CollisionGroupSetCollidable(DOWN_GROUP, "Default", false)
PhysicsService:CollisionGroupSetCollidable(DOWN_GROUP, DOWN_GROUP, false)
PhysicsService:RegisterCollisionGroup(GUARD_GROUP)
PhysicsService:CollisionGroupSetCollidable(GUARD_GROUP, DOWN_GROUP, false)
PhysicsService:RegisterCollisionGroup(PLAYER_GROUP)
PhysicsService:CollisionGroupSetCollidable(PLAYER_GROUP, DOWN_GROUP, false)
PhysicsService:RegisterCollisionGroup(STEADY_GROUP)
PhysicsService:CollisionGroupSetCollidable(STEADY_GROUP, DOWN_GROUP, false)
PhysicsService:CollisionGroupSetCollidable(STEADY_GROUP, PLAYER_GROUP, false)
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

local groupsBefore: { [Model]: string } = setmetatable({}, { __mode = "k" }) :: any -- of who lies down

-- While steady, other players walk through this one instead of pushing. Also ends for someone who just
-- went down.
function Bodies.setSteady(character: Model, root: BasePart, steady: boolean)
	if steady then
		setCollisionGroup(character, STEADY_GROUP)
	elseif root.CollisionGroup == STEADY_GROUP then
		setCollisionGroup(character, PLAYER_GROUP)
	elseif groupsBefore[character] == STEADY_GROUP then
		groupsBefore[character] = PLAYER_GROUP
	end
end

-- On the floor below, even when hit in mid-jump.
function Bodies.layDown(humanoid: Humanoid, root: BasePart, standing: CFrame)
	local character = humanoid.Parent :: Model
	local floor = Characters.findFloor(standing.Position, character) or standing.Position
	humanoid.PlatformStand = true
	root.Anchored = true -- also stops a player's own client from moving it
	if root.CollisionGroup ~= DOWN_GROUP then
		groupsBefore[character] = root.CollisionGroup
	end
	setCollisionGroup(character, DOWN_GROUP)
	root.CFrame = CFrame.new(floor + Vector3.yAxis * getLyingHeight(character, root))
		* standing.Rotation
		* CFrame.Angles(math.pi / 2, 0, 0)
end

function Bodies.standUp(humanoid: Humanoid, root: BasePart, standing: CFrame)
	root.CFrame = standing
	local character = humanoid.Parent :: Model
	setCollisionGroup(character, groupsBefore[character] or "Default")
	groupsBefore[character] = nil
	humanoid.PlatformStand = false
	root.Anchored = false
end

return Bodies
