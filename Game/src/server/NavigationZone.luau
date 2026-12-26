--!strict
-- Makes pathfinding treat every floor alike. Roblox splits the walkable area wherever the floor's
-- material changes, and then sends guards on long detours. One label over the whole map stops that,
-- so the map can use any floor material.
local Workspace = game:GetService("Workspace")

-- Studs, centred on the middle of the map. Everywhere an NPC can walk must be inside.
local SIZE = Vector3.new(400, 60, 400)

local NavigationZone = {}

function NavigationZone.init()
	local zone = Instance.new("Part")
	zone.Name = "NavigationZone"
	zone.Size = SIZE
	zone.Transparency = 1
	zone.Anchored = true
	zone.CanCollide = false
	zone.CanQuery = false
	-- CanTouch must stay on: with it off as well, pathfinding ignores the zone.
	zone.CastShadow = false

	local modifier = Instance.new("PathfindingModifier")
	modifier.Label = "Ground"
	modifier.Parent = zone
	zone.Parent = Workspace
end

return NavigationZone
