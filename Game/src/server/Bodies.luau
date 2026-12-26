--!strict
-- Lays people flat on their back and stands them up again: players and guards.
local PhysicsService = game:GetService("PhysicsService")

local Characters = require(script.Parent.Characters)

local DOWN_GROUP = "Down" -- touches nothing, so a body never blocks a doorway

PhysicsService:RegisterCollisionGroup(DOWN_GROUP)
PhysicsService:CollisionGroupSetCollidable(DOWN_GROUP, "Default", false)
PhysicsService:CollisionGroupSetCollidable(DOWN_GROUP, DOWN_GROUP, false)

local Bodies = {}

local function setCollisionGroup(character: Model, group: string)
	for _, part in character:GetDescendants() do
		if part:IsA("BasePart") then
			part.CollisionGroup = group
		end
	end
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

-- On the floor below, even when hit in mid-jump.
function Bodies.layDown(humanoid: Humanoid, root: BasePart, standing: CFrame)
	local character = humanoid.Parent :: Model
	local floor = Characters.findFloor(standing.Position, character) or standing.Position
	humanoid.PlatformStand = true
	root.Anchored = true -- also stops a player's own client from moving it
	setCollisionGroup(character, DOWN_GROUP)
	root.CFrame = CFrame.new(floor + Vector3.yAxis * getLyingHeight(character, root))
		* standing.Rotation
		* CFrame.Angles(math.pi / 2, 0, 0)
end

function Bodies.standUp(humanoid: Humanoid, root: BasePart, standing: CFrame)
	root.CFrame = standing
	setCollisionGroup(humanoid.Parent :: Model, "Default")
	humanoid.PlatformStand = false
	root.Anchored = false
end

return Bodies
