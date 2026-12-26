--!strict
-- Changes the pose of one character on top of the animation that is playing. Use it in PreSimulation.
type Joint = { constraint: AnimationConstraint, animated: CFrame, written: CFrame? }

local JointPose = {}
JointPose.__index = JointPose

export type JointPose = typeof(setmetatable(
	{} :: { model: Model, joints: { [string]: Joint } },
	JointPose
))

function JointPose.new(model: Model): JointPose
	return setmetatable({ model = model, joints = {} }, JointPose)
end

local function find(self: JointPose, name: string): Joint?
	local joint = self.joints[name]
	if joint and joint.constraint:IsDescendantOf(self.model) then
		return joint
	end
	local constraint = self.model:FindFirstChild(name, true)
	if not (constraint and constraint:IsA("AnimationConstraint")) then
		return nil
	end
	local found: Joint = { constraint = constraint, animated = constraint.Transform, written = nil }
	self.joints[name] = found
	return found
end

-- How the animation has this joint now, or nil without such a joint.
function JointPose.read(self: JointPose, name: string): CFrame?
	local joint = find(self, name)
	if not joint then
		return nil
	end
	-- An animation that skipped this frame left our own pose there: do not change it twice.
	local current = joint.constraint.Transform
	if current ~= joint.written then
		joint.animated = current
	end
	return joint.animated
end

function JointPose.write(self: JointPose, name: string, transform: CFrame)
	local joint = find(self, name)
	if joint then
		joint.constraint.Transform = transform
		joint.written = joint.constraint.Transform
	end
end

return JointPose
