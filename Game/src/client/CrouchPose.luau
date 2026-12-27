--!strict
-- Bends a character into a crouch on top of the animation that is playing: knees bent, leaning forward,
-- the head still looking ahead. A stand-in until there are animations.
local JointPose = require(script.Parent.JointPose)

export type Shape = {
	lean: number, -- radians
	knee: number, -- radians
	lookUp: number, -- radians
	drop: number, -- studs the hips sink
}

-- Arms with nothing in the hands: clear of the feet, the legs, the head and the floor in a crouch walk.
local ARM_OUT = math.rad(20)
local ELBOW_BEND = math.rad(60)
local ARM_SWING = 0.5 -- share of the animation's swing that stays
local REST = CFrame.new()

local CrouchPose = {}

local function getOffset(name: string, shape: Shape, blend: number): CFrame
	if name == "Root" then
		return CFrame.new(0, -shape.drop * blend, 0) * CFrame.Angles(-shape.lean * blend, 0, 0)
	elseif name == "Neck" then
		return CFrame.Angles(shape.lookUp * blend, 0, 0)
	elseif name == "LeftHip" or name == "RightHip" then
		return CFrame.Angles((shape.lean + shape.knee) * blend, 0, 0)
	elseif name == "LeftKnee" or name == "RightKnee" then
		return CFrame.Angles(-2 * shape.knee * blend, 0, 0)
	end
	return CFrame.Angles(shape.knee * blend, 0, 0) -- the ankles keep the feet flat
end

local JOINTS =
	{ "Root", "Neck", "LeftHip", "RightHip", "LeftKnee", "RightKnee", "LeftAnkle", "RightAnkle" }

-- `blend` goes from 0 (upright) to 1. Call it in PreSimulation.
function CrouchPose.apply(joints: JointPose.JointPose, shape: Shape, blend: number)
	for _, name in JOINTS do
		local animated = joints:read(name)
		if animated then
			joints:write(name, getOffset(name, shape, blend) * animated)
		end
	end
end

-- Lifts an arm by `lean`, how far the body leans forward, so that it does not swing back to the feet.
-- `tuck` from 0 (an arm that holds something) to 1 also bends the elbow and calms the swing. Returns the
-- joints it wrote.
function CrouchPose.applyArm(
	joints: JointPose.JointPose,
	side: "Left" | "Right",
	lean: number,
	tuck: number
): { [string]: CFrame }
	local shoulder, elbow = side .. "Shoulder", side .. "Elbow"
	local animatedShoulder, animatedElbow = joints:read(shoulder), joints:read(elbow)
	if not (animatedShoulder and animatedElbow) then
		return {}
	end
	local out = if side == "Left" then -ARM_OUT else ARM_OUT
	local tuckedShoulder = CFrame.Angles(0, 0, out) * REST:Lerp(animatedShoulder, ARM_SWING)
	local tuckedElbow = CFrame.Angles(ELBOW_BEND, 0, 0) * REST:Lerp(animatedElbow, ARM_SWING)
	local arm = {
		[shoulder] = CFrame.Angles(lean, 0, 0) * animatedShoulder:Lerp(tuckedShoulder, tuck),
		[elbow] = animatedElbow:Lerp(tuckedElbow, tuck),
	}
	for name, transform in arm do
		joints:write(name, transform)
	end
	return arm
end

return CrouchPose
