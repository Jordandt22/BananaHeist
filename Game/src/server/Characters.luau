--!strict
-- Small lookups for player characters.
local Players = game:GetService("Players")
local Workspace = game:GetService("Workspace")

local FLOOR_REACH = 50

local Characters = {}

function Characters.getParts(character: Model?): (Humanoid?, BasePart?)
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local root = character and character:FindFirstChild("HumanoidRootPart")
	return humanoid, if root and root:IsA("BasePart") then root else nil
end

function Characters.getDistance(player: Player, position: Vector3): number
	local _, root = Characters.getParts(player.Character)
	return if root then (root.Position - position).Magnitude else math.huge
end

-- The floor below a position, looking through players and, if given, one other character.
function Characters.findFloor(position: Vector3, other: Model?): Vector3?
	local ignore: { Instance } = {}
	if other then
		table.insert(ignore, other)
	end
	for _, player in Players:GetPlayers() do
		if player.Character then
			table.insert(ignore, player.Character)
		end
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignore
	params.CollisionGroup = "Player" -- does not touch people who lie down
	params.RespectCanCollide = true
	local hit = Workspace:Raycast(position, Vector3.yAxis * -FLOOR_REACH, params)
	return if hit then hit.Position else nil
end

return Characters
