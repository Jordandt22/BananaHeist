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

return CrouchPose
