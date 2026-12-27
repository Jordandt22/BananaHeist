--!strict
-- Makes a character go limp and fall over, and gives it its strength back. The server moves the body, so
-- everyone sees the same fall. A body that lies still is held in place until it gets up.
-- A worn Model with the attribute "Cushion", such as a bag, is solid during the fall, so the body comes
-- to lie on it instead of pressing it into the floor.
-- Works through the AnimationConstraints and joint limits that Roblox's R15 models come with.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local RagdollConfig = require(ReplicatedStorage.Shared.Config.RagdollConfig)
local Characters = require(script.Parent.Characters)

type Body = {
	joints: { [AnimationConstraint]: number }, -- their strength
	limbs: { [BasePart]: boolean }, -- whether they were solid; the root part is not one
	rootWasSolid: boolean,
	falling: RBXScriptConnection?,
	gone: RBXScriptConnection?,
	height: number?, -- above the floor, once it lies still
}

local Ragdoll = {}

local bodies: { [Model]: Body } = {}

local function findJoints(character: Model, root: BasePart): { [AnimationConstraint]: number }
	local joints = {}
	for _, joint in character:GetDescendants() do
		if joint:IsA("AnimationConstraint") then
			local from = joint.Attachment0
			if from and from.Parent ~= root then -- the hips stay on the root part
				joints[joint] = joint.MaxTorque
			end
		end
	end
	return joints
end

-- Not what they wear or hold, which is fastened to a limb.
local function findLimbs(character: Model, root: BasePart): { [BasePart]: boolean }
	local limbs = {}
	for _, part in character:GetChildren() do
		if part:IsA("BasePart") and part ~= root and not part.Massless then
			limbs[part] = part.CanCollide
		end
	end
	return limbs
end

local function setAnchored(body: Body, root: BasePart, anchored: boolean)
	root.Anchored = anchored
	for limb in body.limbs do
		limb.Anchored = anchored
	end
end

local function setCushions(character: Model, solid: boolean)
	for _, worn in character:GetChildren() do
		if worn:IsA("Model") and worn.PrimaryPart and worn:GetAttribute("Cushion") then
			worn.PrimaryPart.CanCollide = solid
		end
	end
end

local function getHeight(character: Model, root: BasePart): number?
	local floor = Characters.findFloor(root.Position, character)
	return if floor then root.Position.Y - floor.Y else nil
end

local function stopFalling(body: Body)
	if body.falling then
		body.falling:Disconnect()
		body.falling = nil
	end
end

local function push(body: Body, root: BasePart, away: Vector3, slips: boolean)
	local carried = root.AssemblyLinearVelocity
	if carried.Magnitude > RagdollConfig.MostCarriedSpeed then
		carried = carried.Unit * RagdollConfig.MostCarriedSpeed
	end
	-- Someone who is hit turns around their feet; someone who slips, around their head.
	local pivot = root.Position + Vector3.yAxis * root.Size.Y * (if slips then 0.5 else -1)
	local speed = if slips then RagdollConfig.SlipSpeed else RagdollConfig.ToppleSpeed
	local spin = Vector3.new(away.Z, 0, -away.X) * speed -- turns up towards away
	local lift = if slips then Vector3.yAxis * RagdollConfig.SlipLift else Vector3.zero
	local function throw(part: BasePart)
		part.AssemblyLinearVelocity = carried + lift + spin:Cross(part.Position - pivot)
		part.AssemblyAngularVelocity = spin
	end
	throw(root)
	for limb in body.limbs do
		throw(limb)
	end
end

-- `away` is a level direction of length 1. False for a model whose joints cannot go limp. `onRest` is
-- called when the body lies still, unless it gets up before that.
function Ragdoll.fall(
	character: Model,
	root: BasePart,
	away: Vector3,
	slips: boolean,
	onRest: () -> ()
): boolean
	local joints = findJoints(character, root)
	if next(joints) == nil or not root:IsDescendantOf(Workspace) then
		return false
	end
	local body: Body = {
		joints = joints,
		limbs = findLimbs(character, root),
		rootWasSolid = root.CanCollide,
	}
	bodies[character] = body
	body.gone = character.Destroying:Once(function()
		stopFalling(body)
		bodies[character] = nil
	end)
	setAnchored(body, root, false)
	for joint in joints do
		joint.MaxTorque = 0
		joint.IsKinematic = false
	end
	root:SetNetworkOwner(nil)
	for limb in body.limbs do
		limb:SetNetworkOwner(nil)
	end
	push(body, root, away, slips)

	local start = root.Position
	local seconds = 0
	body.falling = RunService.PreSimulation:Connect(function(dt)
		seconds += dt
		local isStill = seconds >= RagdollConfig.LeastSeconds
			and root.AssemblyLinearVelocity.Magnitude < RagdollConfig.RestSpeed
		local isLost = (root.Position - start).Magnitude > RagdollConfig.MostSlide
		if isStill or isLost or seconds >= RagdollConfig.MostSeconds then
			stopFalling(body)
			setAnchored(body, root, true)
			setCushions(character, false)
			body.height = getHeight(character, root)
			onRest()
			return
		end
		if root:GetNetworkOwner() then
			root:SetNetworkOwner(nil) -- a new character is handed to its player a moment late
		end
		-- Every step, because the humanoid keeps deciding this too.
		root.CanCollide = false -- it is bigger than the body
		for limb in body.limbs do
			limb.CanCollide = true
		end
		setCushions(character, true)
	end)
	return true
end

-- Bodies that lie on something that is gone now drop to the floor below.
function Ragdoll.settle()
	for character, body in bodies do
		local root = character:FindFirstChild("HumanoidRootPart")
		if body.height and root and root:IsA("BasePart") then
			local height = getHeight(character, root)
			if height and height > body.height then
				character:PivotTo(character:GetPivot() - Vector3.yAxis * (height - body.height))
			end
		end
	end
end

-- Joints as strong as before. The root part stays anchored, for the caller to put in its place.
function Ragdoll.recover(character: Model, root: BasePart)
	local body = bodies[character]
	if not body then
		return
	end
	bodies[character] = nil
	stopFalling(body)
	if body.gone then
		body.gone:Disconnect()
	end
	setAnchored(body, root, false)
	root.Anchored = true
	root.CanCollide = body.rootWasSolid
	setCushions(character, false)
	for limb, wasSolid in body.limbs do
		limb.CanCollide = wasSolid
		limb.AssemblyLinearVelocity = Vector3.zero
		limb.AssemblyAngularVelocity = Vector3.zero
	end
	for joint, strength in body.joints do
		joint.IsKinematic = true
		joint.MaxTorque = strength
	end
end

return Ragdoll
