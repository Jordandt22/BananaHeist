--!strict
-- Raises the manager's hands while the banana gun is pointed at him. A stand-in until there is an
-- animation.
local CollectionService = game:GetService("CollectionService")
local RunService = game:GetService("RunService")

local JointPose = require(script.Parent.Parent.JointPose)

local MANAGER_TAG = "Manager"
local BLEND_SECONDS = 0.2
local RAISED: { [string]: CFrame } = {
	LeftShoulder = CFrame.Angles(math.rad(165), 0, math.rad(-20)),
	RightShoulder = CFrame.Angles(math.rad(165), 0, math.rad(20)),
	LeftElbow = CFrame.Angles(math.rad(15), 0, 0),
	RightElbow = CFrame.Angles(math.rad(15), 0, 0),
}

type Pose = { joints: JointPose.JointPose, blend: number }

local HandsUpController = {}

local poses: { [Instance]: Pose } = {}

function HandsUpController.init()
	CollectionService:GetInstanceRemovedSignal(MANAGER_TAG):Connect(function(manager)
		poses[manager] = nil
	end)
	RunService.PreSimulation:Connect(function(dt)
		for _, manager in CollectionService:GetTagged(MANAGER_TAG) do
			local raised = manager:GetAttribute("HandsUp") == true
			local pose = poses[manager]
			if not pose and raised and manager:IsA("Model") then
				pose = { joints = JointPose.new(manager), blend = 0 }
				poses[manager] = pose
			end
			if pose and (raised or pose.blend > 0) then
				local change = if raised then dt else -dt
				pose.blend = math.clamp(pose.blend + change / BLEND_SECONDS, 0, 1)
				for name, transform in RAISED do
					local animated = pose.joints:read(name)
					if animated then
						pose.joints:write(name, animated:Lerp(transform, pose.blend))
					end
				end
			end
		end
	end)
end

return HandsUpController
