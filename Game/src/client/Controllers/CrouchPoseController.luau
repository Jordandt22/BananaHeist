--!strict
-- Bends every player who is crouching. The arm with the banana gun goes up by as much as the body leans, so the barrel stays
-- level. A stand-in until there is a crouch animation.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local MovementConfig = require(ReplicatedStorage.Shared.Config.MovementConfig)
local CrouchPose = require(script.Parent.Parent.CrouchPose)
local JointPose = require(script.Parent.Parent.JointPose)

local BLEND_SECONDS = 0.15
local GUN_ARM = "RightShoulder"
local LEG_SHARE = 0.73 -- how much of the drop the legs make; the lean makes the rest
local SHAPE: CrouchPose.Shape = {
	lean = math.rad(35),
	knee = math.rad(55),
	lookUp = math.rad(28),
	drop = MovementConfig.CrouchDrop * LEG_SHARE,
}

type Pose = { joints: JointPose.JointPose, blend: number }

local CrouchPoseController = {}

local poses: { [Player]: Pose } = {}

local function getPose(player: Player, character: Model): Pose
	local pose = poses[player]
	if not pose or pose.joints.model ~= character then
		pose = { joints = JointPose.new(character), blend = 0 }
		poses[player] = pose
	end
	return pose
end

local function apply(pose: Pose, holdsGun: boolean)
	CrouchPose.apply(pose.joints, SHAPE, pose.blend)
	local animated = pose.joints:read(GUN_ARM)
	if holdsGun and animated then
		pose.joints:write(GUN_ARM, CFrame.Angles(SHAPE.lean * pose.blend, 0, 0) * animated)
	end
end

function CrouchPoseController.init()
	Players.PlayerRemoving:Connect(function(player)
		poses[player] = nil
	end)
	RunService.PreSimulation:Connect(function(dt)
		for _, player in Players:GetPlayers() do
			local character = player.Character
			if character then
				local crouching = player:GetAttribute("Crouching") == true
				local pose = getPose(player, character)
				if crouching or pose.blend > 0 then
					local change = if crouching then dt else -dt
					pose.blend = math.clamp(pose.blend + change / BLEND_SECONDS, 0, 1)
					apply(pose, player:GetAttribute("HoldingWeapon") == true)
				end
			end
		end
	end)
end

return CrouchPoseController
