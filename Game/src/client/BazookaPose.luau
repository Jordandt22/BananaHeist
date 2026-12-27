--!strict
-- How the right arm holds the bazooka so that it rests on the shoulder: joint turns in degrees, worked out
-- on the monkey model by 3D Modeling 1.
local JointPose = require(script.Parent.JointPose)

local SHOULDER = "RightShoulder"

local function turn(x: number, y: number, z: number): CFrame
	return CFrame.Angles(math.rad(x), math.rad(y), math.rad(z))
end

local ARM: { [string]: CFrame } = {
	[SHOULDER] = turn(5.5, 3.3, 16.2),
	RightElbow = turn(81.2, 25.4, -12.0),
	RightWrist = turn(14.3, -39.9, 19.2),
}

local BazookaPose = {}

-- `blend` from 0 (the animation) to 1. `lean` is how far the arm goes up, in radians, against the body
-- bending forward. `from` has the joints that differ from the animation at 0.
function BazookaPose.apply(
	joints: JointPose.JointPose,
	blend: number,
	lean: number,
	from: { [string]: CFrame }
)
	for name, held in ARM do
		local animated = joints:read(name)
		if animated then
			local wanted = if name == SHOULDER then CFrame.Angles(lean, 0, 0) * held else held
			joints:write(name, (from[name] or animated):Lerp(wanted, blend))
		end
	end
end

return BazookaPose
