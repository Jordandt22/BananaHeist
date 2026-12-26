--!strict
-- Bends everyone who is crouching: knees bent, leaning forward, on top of the animation that is
-- playing. The arm with the banana gun goes up by as much as the body leans, so the barrel stays
-- level. A stand-in until there is a crouch animation.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local MovementConfig = require(ReplicatedStorage.Shared.Config.MovementConfig)
local JointPose = require(script.Parent.Parent.JointPose)

local BLEND_SECONDS = 0.15
local LEAN = math.rad(35)
local KNEE = math.rad(55)
local LOOK_UP = math.rad(28) -- the head keeps looking ahead
local GUN_ARM = "RightShoulder"
local LEG_SHARE = 0.73 -- how much of the drop the legs make; the lean makes the rest

type Pose = { joints: JointPose.JointPose, blend: number }

local CrouchPoseController = {}

local poses: { [Player]: Pose } = {}

local function getOffset(name: string, blend: number): CFrame
	if name == "Root" then
		local drop = MovementConfig.CrouchDrop * LEG_SHARE
		return CFrame.new(0, -drop * blend, 0) * CFrame.Angles(-LEAN * blend, 0, 0)
	elseif name == "Neck" then
		return CFrame.Angles(LOOK_UP * blend, 0, 0)
	elseif name == GUN_ARM then
		return CFrame.Angles(LEAN * blend, 0, 0)
	elseif name == "LeftHip" or name == "RightHip" then
		return CFrame.Angles((LEAN + KNEE) * blend, 0, 0)
	elseif name == "LeftKnee" or name == "RightKnee" then
		return CFrame.Angles(-2 * KNEE * blend, 0, 0)
	end
	return CFrame.Angles(KNEE * blend, 0, 0) -- the ankles keep the feet flat
end

local JOINTS =
	{ "Root", "Neck", "LeftHip", "RightHip", "LeftKnee", "RightKnee", "LeftAnkle", "RightAnkle" }

local function getPose(player: Player, character: Model): Pose
	local pose = poses[player]
	if not pose or pose.joints.model ~= character then
		pose = { joints = JointPose.new(character), blend = 0 }
		poses[player] = pose
	end
	return pose
end

local function bend(pose: Pose, name: string)
	local animated = pose.joints:read(name)
	if animated then
		pose.joints:write(name, getOffset(name, pose.blend) * animated)
	end
end

local function apply(pose: Pose, holdsGun: boolean)
	for _, name in JOINTS do
		bend(pose, name)
	end
	if holdsGun then
		bend(pose, GUN_ARM)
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
