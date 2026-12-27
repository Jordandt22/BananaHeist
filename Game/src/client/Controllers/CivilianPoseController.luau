--!strict
-- Shows scared customers: crouched low with their hands on their head, trembling. A stand-in until there
-- is an animation.
-- A model with a long stiff coat has the attribute "CrouchDrop": how many studs its hips may sink before
-- the coat touches the floor. It also leans from the waist, so the coat stays upright.
local CollectionService = game:GetService("CollectionService")
local RunService = game:GetService("RunService")

local CrouchPose = require(script.Parent.Parent.CrouchPose)
local JointPose = require(script.Parent.Parent.JointPose)

local CIVILIAN_TAG = "Civilian"
local BLEND_SECONDS = 0.3
local KNEE = math.rad(68)
local LEAN = math.rad(40)
local WAIST_LEAN = math.rad(25)
local ARMS: { [string]: CFrame } = {
	LeftShoulder = CFrame.Angles(math.rad(150), 0, math.rad(-15)),
	RightShoulder = CFrame.Angles(math.rad(150), 0, math.rad(15)),
	LeftElbow = CFrame.Angles(math.rad(100), 0, 0),
	RightElbow = CFrame.Angles(math.rad(100), 0, 0),
}
local TREMBLE_STUDS = 0.025
local TREMBLES_PER_SECOND = 9

type Pose = {
	joints: JointPose.JointPose,
	shape: CrouchPose.Shape,
	waistLean: number, -- radians
	blend: number,
	phase: number,
}

local CivilianPoseController = {}

local poses: { [Instance]: Pose } = {}

-- From one joint to the next within a body part.
local function getBone(model: Model, partName: string, top: string, bottom: string): Vector3
	local part = model:FindFirstChild(partName)
	local from = part and part:FindFirstChild(top)
	local to = part and part:FindFirstChild(bottom)
	return if from
			and from:IsA("Attachment")
			and to
			and to:IsA("Attachment")
		then to.Position - from.Position
		else Vector3.zero
end

-- How much higher a bone's lower end gets, against its upper end, when the bone turns.
local function getRise(bone: Vector3, angle: number): number
	return (CFrame.Angles(angle, 0, 0) * bone).Y - bone.Y
end

-- How far the hips sink depends on how long the legs are, or the feet leave the floor.
local function createPose(model: Model): Pose
	local hip = getBone(model, "LowerTorso", "RootRigAttachment", "LeftHipRigAttachment")
	local thigh = getBone(model, "LeftUpperLeg", "LeftHipRigAttachment", "LeftKneeRigAttachment")
	local shin = getBone(model, "LeftLowerLeg", "LeftKneeRigAttachment", "LeftAnkleRigAttachment")
	local legs = thigh.Magnitude + shin.Magnitude
	-- From the real joints: not every knee sits straight between hip and ankle, and leaning lifts the hips.
	local knee = KNEE
	local drop = getRise(hip, -LEAN) + getRise(thigh, KNEE) + getRise(shin, -KNEE)
	local limit = model:GetAttribute("CrouchDrop")
	local inCoat = typeof(limit) == "number" -- also when the legs are too short to sink that far
	if typeof(limit) == "number" and legs > 0 then
		drop = math.clamp(limit, 0, drop)
		knee = math.acos(1 - drop / legs)
	end
	return {
		joints = JointPose.new(model),
		shape = {
			lean = if inCoat then 0 else LEAN,
			knee = knee,
			lookUp = math.rad(10),
			drop = drop,
		},
		waistLean = if inCoat then WAIST_LEAN else 0,
		blend = 0,
		phase = math.random() * 2 * math.pi,
	}
end

local function update(pose: Pose)
	CrouchPose.apply(pose.joints, pose.shape, pose.blend)
	for name, raised in ARMS do
		local animated = pose.joints:read(name)
		if animated then
			pose.joints:write(name, animated:Lerp(raised, pose.blend))
		end
	end
	local waist = pose.joints:read("Waist")
	if waist then
		local angle = os.clock() * TREMBLES_PER_SECOND * 2 * math.pi + pose.phase
		local shake = Vector3.xAxis * math.sin(angle) * TREMBLE_STUDS * pose.blend
		local lean = CFrame.Angles(-pose.waistLean * pose.blend, 0, 0)
		pose.joints:write("Waist", lean * waist + shake)
	end
end

function CivilianPoseController.init()
	CollectionService:GetInstanceRemovedSignal(CIVILIAN_TAG):Connect(function(civilian)
		poses[civilian] = nil
	end)
	RunService.PreSimulation:Connect(function(dt)
		for _, civilian in CollectionService:GetTagged(CIVILIAN_TAG) do
			local cowering = civilian:GetAttribute("CivilianState") == "Cowering"
			local pose = poses[civilian]
			if not pose and cowering and civilian:IsA("Model") then
				pose = createPose(civilian)
				poses[civilian] = pose
			end
			if pose and (cowering or pose.blend > 0) then
				local change = if cowering then dt else -dt
				pose.blend = math.clamp(pose.blend + change / BLEND_SECONDS, 0, 1)
				update(pose)
			end
		end
	end)
end

return CivilianPoseController
