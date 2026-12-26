-- Finishes a character uploaded from kit/rig15.py and puts it in ServerStorage.Characters.<FOLDER>.<NAME>, or straight
-- in Characters when FOLDER is "".
-- Run in Studio's Edit mode with execute_luau, after filling in the values below: ASSET from Art/assets.json, POINTS from
-- out/<Name>/rig/rig.json ("points"). Roblox's importer already builds the R15 joints, the Humanoid and the
-- HumanoidRootPart; this adds the rest. It never replaces a model that is already there.
local ASSET, FOLDER, NAME = 138012690298280, "Guards", "Tall"
-- meshes besides the 15 body parts and the part each one hangs on, such as { Tail = "LowerTorso" }: they never collide
local EXTRAS: { [string]: string } = {}
local POINTS = {
	HatAttachment = { "Head", Vector3.new(0, 5.95, 0) },
	LeftGripAttachment = { "LeftHand", Vector3.new(-0.5507, 1.8574, 0.02) },
	RightGripAttachment = { "RightHand", Vector3.new(0.5507, 1.8574, 0.02) },
	LeftShoulderAttachment = { "LeftUpperArm", Vector3.new(-0.4762, 3.486, 0.05) },
	RightShoulderAttachment = { "RightUpperArm", Vector3.new(0.4762, 3.486, 0.05) },
}

local ServerStorage = game:GetService("ServerStorage")
local characters = ServerStorage:FindFirstChild("Characters")
local folder = if FOLDER == "" then characters else characters and characters:FindFirstChild(FOLDER)
assert(not (folder and folder:FindFirstChild(NAME)), NAME .. " is already in the place")

local model = game:GetObjects("rbxassetid://" .. ASSET)[1]
assert(model and model:IsA("Model"), "the asset did not load as a Model")
local humanoid = model:FindFirstChildOfClass("Humanoid")
local root = model:FindFirstChild("HumanoidRootPart")
assert(humanoid and humanoid.RigType == Enum.HumanoidRigType.R15 and root, "not imported as an R15 rig")

-- the importer leaves the root at the origin and the body standing on it: move the root to where its joint puts it
local torso = model.LowerTorso
local importedRoot = root.Position
root.CFrame = torso.CFrame * torso.RootRigAttachment.CFrame * root.RootRigAttachment.CFrame:Inverse()

-- it also leaves extra meshes and their first bone that far below the body, and joins them to nothing
local lift, extras = root.Position - importedRoot, 0
for name, holder in EXTRAS do
	extras += 1
	local part, on = model:FindFirstChild(name), model[holder]
	assert(part and part:IsA("MeshPart"), name .. " is missing")
	part.CFrame += lift
	for _, bone in on:GetChildren() do
		if bone:IsA("Bone") and bone.Name:find("^" .. name) then
			bone.CFrame += on.CFrame:VectorToObjectSpace(lift)
		end
	end
	local weld = Instance.new("Weld")
	weld.Name = name .. "Weld"
	weld.Part0, weld.Part1 = on, part
	weld.C0 = on.CFrame:ToObjectSpace(part.CFrame)
	weld.Parent = part
	part.CanCollide = false
	part.CanTouch = false
	part.CanQuery = false
	part.Massless = true
end

local parts = 0
for _, part in model:GetChildren() do
	if part:IsA("BasePart") then
		part.Anchored = false
		if part:IsA("MeshPart") then
			parts += 1
		end
	end
end
assert(parts == 15 + extras, `expected {15 + extras} mesh parts, got {parts}`)

for name, point in POINTS do
	local part = model[point[1]]
	local attachment = Instance.new("Attachment")
	attachment.Name = name
	local turn = if name:find("Grip") then CFrame.Angles(-math.pi / 2, 0, 0) else CFrame.identity
	attachment.CFrame = part.CFrame:ToObjectSpace(CFrame.new(point[2]) * turn)
	attachment.Parent = part
end

if not humanoid:FindFirstChildOfClass("Animator") then
	Instance.new("Animator").Parent = humanoid
end
humanoid.AutomaticScalingEnabled = false -- keeps the size it was modelled at
model.PrimaryPart = root

-- every part shares one set of maps: clear the importer's all-metal map once, then copy that one everywhere
local surface = model.Head:FindFirstChildOfClass("SurfaceAppearance"):Clone()
surface.MetalnessMap = ""
for _, part in model:GetChildren() do
	local old = part:FindFirstChildOfClass("SurfaceAppearance")
	if old then
		old:Destroy()
		surface:Clone().Parent = part
	end
end

model.Name = NAME
if not characters then
	characters = Instance.new("Folder")
	characters.Name = "Characters"
	characters.Parent = ServerStorage
end
if FOLDER == "" then
	folder = characters
elseif not folder then
	folder = Instance.new("Folder")
	folder.Name = FOLDER
	folder.Parent = characters
end
model.Parent = folder
-- boxes are cheaper, and nothing needs the exact shape. Set before the model is in the place, this does nothing.
for _, part in model:GetChildren() do
	if part:IsA("MeshPart") then
		part.CollisionFidelity = Enum.CollisionFidelity.Box
	end
end
game:GetService("ChangeHistoryService"):SetWaypoint("Add " .. NAME)
return {
	path = model:GetFullName(),
	hipHeight = humanoid.HipHeight,
	feetToRootBottom = root.Position.Y - root.Size.Y / 2,
}
