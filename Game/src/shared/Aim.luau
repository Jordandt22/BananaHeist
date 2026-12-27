--!strict
-- What the banana gun points at. The client uses it for the crosshair and the server for the shot, so
-- both agree.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local Workspace = game:GetService("Workspace")

local FARTHEST = 10_000 -- studs from the middle of the map

local Aim = {}

-- Whether a value a client sent is a real place.
function Aim.isPoint(value: unknown): boolean
	return typeof(value) == "Vector3" and (value :: Vector3).Magnitude <= FARTHEST -- false for NaN
end

-- The model with this tag that an instance belongs to.
function Aim.findTagged(instance: Instance?, tag: string): Model?
	local current = instance
	while current do
		if current:IsA("Model") and CollectionService:HasTag(current, tag) then
			return current
		end
		current = current.Parent
	end
	return nil
end

-- The first thing in a straight line, looking through players. Returns where the line ends and what
-- it hit.
function Aim.cast(from: Vector3, direction: Vector3, range: number): (Vector3, Instance?)
	if direction.Magnitude < 1e-3 then
		return from, nil
	end
	local ignore: { Instance } = {}
	for _, player in Players:GetPlayers() do
		if player.Character then
			table.insert(ignore, player.Character)
		end
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignore
	params.CollisionGroup = "Player" -- does not touch people who lie down
	local reach = direction.Unit * range
	local hit = Workspace:Raycast(from, reach, params)
	if hit then
		return hit.Position, hit.Instance
	end
	return from + reach, nil
end

return Aim
