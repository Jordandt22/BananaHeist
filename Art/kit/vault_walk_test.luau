-- Can guards walk through the round vault opening? Run on the SERVER while a playtest is running (execute_luau,
-- datamodel_type Server): it builds a plain copy of the opening far from the bank and removes it at the end, and
-- nothing is saved. Takes about a minute. Shape: Art/build/VaultDoor.py and VaultFrame.py, times 1.2.
-- Local axes: x across, y up from the floor, +z the staff hall, -z the vault, wall centre at z 0.
local PathfindingService = game:GetService("PathfindingService")
local RunService = game:GetService("RunService")
local ServerStorage = game:GetService("ServerStorage")
assert(RunService:IsRunning() and RunService:IsServer(), "run this on the server during a playtest")

local AGENT = { AgentRadius = 2.75, AgentHeight = 6, AgentCanJump = false } -- as in GuardWalker.luau
local K, DOOR_R, HOLE_R, HOLE_Y = 1.2, 5.6, 5.404 * 1.2, (5.7 - 0.154) * 1.2
local SILL, HALF, HALL, PEAK, VAULT, LIP = 1.6, 4.06, 0.92, 0.56, -0.76, -1.34
local ORIGIN = Vector3.new(600, 40, 600)

local folder = Instance.new("Folder")
folder.Name = "TEMP_VaultWalkTest"
folder.Parent = workspace

local function block(name: string, size: Vector3, cf: CFrame): Part
	local p = Instance.new("Part")
	p.Name, p.Size, p.CFrame, p.Anchored = name, size, cf + ORIGIN, true
	p.Parent = folder
	return p
end

-- a slab whose top runs from (z0, y0) to (z1, y1), between x0 and x1
local function slope(name: string, x0: number, x1: number, z0: number, y0: number, z1: number, y1: number): Part
	local a, b = Vector3.new(0, y0, z0), Vector3.new(0, y1, z1)
	local cf = CFrame.lookAt((a + b) / 2, b) * CFrame.new(0, -0.2, 0)
	return block(name, Vector3.new(x1 - x0, 0.4, (b - a).Magnitude), cf + Vector3.new((x0 + x1) / 2, 0, 0))
end

block("Floor", Vector3.new(40, 2, 44), CFrame.new(0, -1, 0))
for _, side in { -1, 1 } do
	block("Wall", Vector3.new(13, 17, 1), CFrame.new(side * 13.5, 8.5, 0)) -- the ring closes the rest
	block("Leg", Vector3.new(3.2, SILL, HALL - VAULT), CFrame.new(side * (HALF + 1.6), SILL / 2, (HALL + VAULT) / 2))
end
block("Lintel", Vector3.new(14, 3, 1), CFrame.new(0, 15.5, 0))
slope("Ramp", -HALF, HALF, HALL + 2.88, 0.06, HALL - 0.12, SILL)
block("Sill", Vector3.new(2 * HALF, SILL, HALL - PEAK), CFrame.new(0, SILL / 2, (HALL + PEAK) / 2))
for i = 0, 15 do -- the dip that follows the bottom edge of the door, then the lip
	local x0 = -HALF + 2 * HALF * i / 16
	local x1 = x0 + 2 * HALF / 16
	local x = (x0 + x1) / 2 / K
	local low = math.min(SILL - 0.02, (5.7 - math.sqrt(DOOR_R ^ 2 - x * x)) * K + 0.02)
	slope("Dip", x0, x1, PEAK, SILL, VAULT, low)
	local lip = math.max((5.7 - math.sqrt(5.67 ^ 2 - x * x)) * K, 0.02)
	block("Lip", Vector3.new(x1 - x0, lip, VAULT - LIP), CFrame.new((x0 + x1) / 2, lip / 2, (VAULT + LIP) / 2))
end
local corner = math.atan2(SILL - HOLE_Y, HALF)
for i = 0, 39 do -- the round sides and top
	local a = corner + (math.pi - 2 * corner) * (i + 0.5) / 40
	local out = Vector3.new(math.cos(a), math.sin(a), 0)
	local width = HOLE_R * (math.pi - 2 * corner) / 40 * 1.25
	block("Ring", Vector3.new(1.8, width, HALL - VAULT), CFrame.new(Vector3.new(0, HOLE_Y, (HALL + VAULT) / 2) + out * (HOLE_R + 0.9)) * CFrame.Angles(0, 0, a))
end

local function findPath(from: Vector3, to: Vector3): (string, { PathWaypoint })
	local path = PathfindingService:CreatePath(AGENT)
	local ok, err = pcall(function()
		path:ComputeAsync(from + ORIGIN, to + ORIGIN)
	end)
	return if ok then path.Status.Name else tostring(err), if ok then path:GetWaypoints() else {}
end

local lines = {}
local function say(text: string)
	table.insert(lines, text)
end

local function walk(model: Model, from: Vector3, to: Vector3): string
	local status, points = findPath(from, to)
	if status ~= "Success" then
		return "no path (" .. status .. ")"
	end
	local guard = model:Clone()
	guard.Parent = folder
	local humanoid = guard:FindFirstChildOfClass("Humanoid") :: Humanoid
	local root = guard:FindFirstChild("HumanoidRootPart") :: BasePart
	for _, d in guard:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = false
		elseif d:IsA("BaseScript") then
			d.Enabled = false
		end
	end
	guard:PivotTo(CFrame.new(from + ORIGIN + Vector3.new(0, 4, 0)))
	root:SetNetworkOwner(nil)
	humanoid.WalkSpeed = 14 -- chasing, the time a guard would follow someone into the vault
	task.wait(1)
	local start, top = os.clock(), -math.huge
	for _, point in points do
		local began = os.clock()
		repeat
			humanoid:MoveTo(point.Position)
			task.wait()
			top = math.max(top, root.Position.Y - ORIGIN.Y)
		until ((root.Position - point.Position) * Vector3.new(1, 0, 1)).Magnitude < 1.5 or os.clock() - began > 4
	end
	local at = root.Position - ORIGIN
	local through = math.sign(at.Z) == math.sign(to.Z) and math.abs(at.Z) > 4
	local text = string.format("%s in %.1f s, ended at x %.1f z %.1f, height %.2f", if through then "WALKED THROUGH" else "STUCK", os.clock() - start, at.X, at.Z, at.Y)
	guard:Destroy()
	return text
end

local ok, err = pcall(function()
	local characters = ServerStorage:FindFirstChild("Characters")
	local guards = {}
	local stored = if characters then characters:FindFirstChild("Guards") else nil
	for _, m in if stored then stored:GetChildren() else {} do
		if m:IsA("Model") then
			table.insert(guards, m)
		end
	end
	if #guards == 0 then
		say("no guard models found in ServerStorage.Characters.Guards, so only the paths are tested")
	end
	for _, wedge in { false, true } do
		if wedge then -- a gentle hidden slope over the dip, for walking only
			local w = slope("HiddenWedge", -HALF, HALF, PEAK, SILL, VAULT - 3, 0.05)
			w.Transparency = 1
		end
		task.wait(3) -- the path map needs a moment after a change
		local name = if wedge then "with hidden wedge" else "as modelled"
		for _, way in { { "hall to vault", 1 }, { "vault to hall", -1 } } do
			local good, total, note = 0, 0, ""
			for _, x in { -12, -6, 0, 6, 12 } do
				local status, points = findPath(Vector3.new(x, 0.5, 14 * way[2]), Vector3.new(-x / 2, 0.5, -14 * way[2]))
				total += 1
				if status == "Success" then
					good += 1
				else
					note = " last problem: " .. status
				end
				if x == 0 then
					note ..= string.format(" (%d waypoints)", #points)
				end
			end
			say(string.format("%s, %s: %d of %d paths found%s", name, way[1], good, total, note))
			for _, g in guards do
				say("   " .. g.Name .. ": " .. walk(g, Vector3.new(5, 0.5, 14 * way[2]), Vector3.new(-3, 0.5, -14 * way[2])))
			end
		end
	end
end)
folder:Destroy()
if not ok then
	say("test failed: " .. tostring(err))
end
return table.concat(lines, "\n")
