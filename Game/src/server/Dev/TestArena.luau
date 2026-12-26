--!strict
-- A small detection test area, built while playing in Studio and never saved to the place.
-- Left side: public. Right side (red floor): staff area, with one guard and two walls for cover.
local Workspace = game:GetService("Workspace")

local ORIGIN = CFrame.new(0, 100, -500)
local SPAWN = ORIGIN * CFrame.new(-30, 4, 0) * CFrame.Angles(0, math.rad(-90), 0)

local TestArena = {}

local function block(parent: Instance, name: string, size: Vector3, position: Vector3): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Anchored = true
	part.Size = size
	part.CFrame = ORIGIN * CFrame.new(position)
	part.TopSurface = Enum.SurfaceType.Smooth
	part.Parent = parent
	return part
end

local function marker(parent: Instance, name: string, size: Vector3, position: Vector3): Part
	local part = block(parent, name, size, position)
	part.Transparency = 1
	part.CanCollide = false
	part.CanTouch = false
	part.CanQuery = false
	return part
end

local function build(): Folder
	local arena = Instance.new("Folder")
	arena.Name = "TEMP_TestArena"

	block(arena, "PublicFloor", Vector3.new(40, 1, 60), Vector3.new(-20, -0.5, 0))
	local staffFloor = block(arena, "StaffFloor", Vector3.new(40, 1, 60), Vector3.new(20, -0.5, 0))
	staffFloor.Color = Color3.fromRGB(200, 90, 80)
	block(arena, "WallA", Vector3.new(1.5, 10, 12), Vector3.new(4, 5, 12))
	block(arena, "WallB", Vector3.new(12, 10, 1.5), Vector3.new(20, 5, 0))

	local zone = marker(arena, "StaffZone", Vector3.new(40, 12, 60), Vector3.new(20, 6, 0))
	zone:SetAttribute("ZoneName", "In the staff area")
	zone:AddTag("SuspiciousZone")

	local route = Instance.new("Folder")
	route.Name = "Patrol"
	for index, position in
		{
			Vector3.new(10, 0, -20),
			Vector3.new(30, 0, -20),
			Vector3.new(30, 0, 20),
			Vector3.new(10, 0, 20),
		}
	do
		marker(route, tostring(index), Vector3.one, position)
	end
	route:AddTag("GuardPatrol")
	route.Parent = arena

	arena.Parent = Workspace
	return arena
end

function TestArena.send(player: Player)
	if not Workspace:FindFirstChild("TEMP_TestArena") then
		build()
	end
	player:RequestStreamAroundAsync(SPAWN.Position)
	local character = player.Character
	if character then
		character:PivotTo(SPAWN)
	end
end

return TestArena
