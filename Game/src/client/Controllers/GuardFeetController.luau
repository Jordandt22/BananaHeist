--!strict
-- Keeps the feet of short-legged guards on the floor. The older walk clips (see GuardAnimator) move
-- the hips as far up and down as they would on legs of the usual length.
local CollectionService = game:GetService("CollectionService")
local RunService = game:GetService("RunService")

local JointPose = require(script.Parent.Parent.JointPose)

local GUARD_TAG = "Guard"
local USUAL_HIP_HEIGHT = 2

local GuardFeetController = {}

local poses: { [Instance]: JointPose.JointPose } = {}

function GuardFeetController.init()
	CollectionService:GetInstanceRemovedSignal(GUARD_TAG):Connect(function(guard)
		poses[guard] = nil
	end)
	RunService.PreSimulation:Connect(function()
		for _, guard in CollectionService:GetTagged(GUARD_TAG) do
			local humanoid = guard:FindFirstChildOfClass("Humanoid")
			if humanoid and guard:IsA("Model") and guard:GetAttribute("WideArms") then
				local joints = poses[guard] or JointPose.new(guard)
				poses[guard] = joints
				local animated = joints:read("Root")
				if animated then
					local share = math.min(humanoid.HipHeight / USUAL_HIP_HEIGHT, 1)
					joints:write("Root", animated.Rotation + animated.Position * share)
				end
			end
		end
	end)
end

return GuardFeetController
