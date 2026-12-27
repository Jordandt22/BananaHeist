--!strict
-- Bends every player who is crouching and puts the bazooka on the shoulder of who holds it. The arms go up
-- by as much as the body leans: a gun or the drill stays level and empty hands stay off the feet. The bazooka
-- leans along partly. A stand-in until there are animations.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local MovementConfig = require(ReplicatedStorage.Shared.Config.MovementConfig)
local BazookaPose = require(script.Parent.Parent.BazookaPose)
local CrouchPose = require(script.Parent.Parent.CrouchPose)
local JointPose = require(script.Parent.Parent.JointPose)

local BLEND_SECONDS = 0.15
local BAZOOKA_TAG = "Bazooka"
local BAZOOKA_LEVEL = 0.5 -- 1 keeps the tube level in a crouch, but then its rear end is in the bag
local LEG_SHARE = 0.645 -- how much of the drop the legs make; the lean makes the rest
local SHAPE: CrouchPose.Shape = {
	lean = math.rad(50),
	knee = math.rad(75),
	lookUp = math.rad(40),
	drop = MovementConfig.CrouchDrop * LEG_SHARE,
}

-- The numbers are how far, 0 to 1; `empty` is the right hand with nothing in it.
type Pose = { joints: JointPose.JointPose, blend: number, bazooka: number, empty: number }

local CrouchPoseController = {}

local poses: { [Player]: Pose } = {}

local function getPose(player: Player, character: Model): Pose
	local pose = poses[player]
	if not pose or pose.joints.model ~= character then
		pose = { joints = JointPose.new(character), blend = 0, bazooka = 0, empty = 1 }
		poses[player] = pose
	end
	return pose
end

local function holdsBazooka(character: Model): boolean
	local tool = character:FindFirstChildOfClass("Tool")
	return tool ~= nil and tool:HasTag(BAZOOKA_TAG)
end

local function hasEmptyHand(player: Player): boolean
	return player:GetAttribute("HoldingWeapon") ~= true and player:GetAttribute("Drilling") ~= true
end

local function step(blend: number, on: boolean, dt: number): number
	return math.clamp(blend + (if on then dt else -dt) / BLEND_SECONDS, 0, 1)
end

local function update(player: Player, character: Model, dt: number)
	local pose = getPose(player, character)
	-- At 0 once more, to leave the plain animation behind.
	local wasCrouching, wasBazooka = pose.blend > 0, pose.bazooka > 0
	local wearsBazooka = holdsBazooka(character) and player:GetAttribute("Down") ~= true
	pose.blend = step(pose.blend, player:GetAttribute("Crouching") == true, dt)
	pose.bazooka = step(pose.bazooka, wearsBazooka, dt)
	pose.empty = step(pose.empty, hasEmptyHand(player), dt)
	local lean = SHAPE.lean * pose.blend
	local rightArm: { [string]: CFrame } = {}
	if wasCrouching or pose.blend > 0 then
		CrouchPose.apply(pose.joints, SHAPE, pose.blend)
		CrouchPose.applyArm(pose.joints, "Left", lean, pose.blend)
		rightArm = CrouchPose.applyArm(pose.joints, "Right", lean, pose.blend * pose.empty)
	end
	if wasBazooka or pose.bazooka > 0 then
		BazookaPose.apply(pose.joints, pose.bazooka, lean * BAZOOKA_LEVEL, rightArm)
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
				update(player, character, dt)
			end
		end
	end)
end

return CrouchPoseController
