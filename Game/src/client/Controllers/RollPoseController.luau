--!strict
-- Shows players rolling: tucked up and turning over once, the way they move. A stand-in until there is
-- an animation. Others start when the player attribute "RolledAt" changes; your own roll at once.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local MovementConfig = require(ReplicatedStorage.Shared.Config.MovementConfig)
local CrouchPose = require(script.Parent.Parent.CrouchPose)
local JointPose = require(script.Parent.Parent.JointPose)

local TUCK_SHARE = 0.2 -- of the roll, to curl up and again to stand up
local SHAPE: CrouchPose.Shape =
	{ lean = 0, knee = math.rad(75), lookUp = math.rad(-40), drop = 1.32 }

type Roll = { joints: JointPose.JointPose, axis: Vector3, startedAt: number }

local RollPoseController = {}

local rolls: { [Player]: Roll } = {}

local function update(player: Player, roll: Roll)
	local share = (os.clock() - roll.startedAt) / MovementConfig.RollSeconds
	if share >= 1 or player.Character ~= roll.joints.model then
		rolls[player] = nil
		return
	end
	local blend = math.clamp(math.min(share, 1 - share) / TUCK_SHARE, 0, 1)
	CrouchPose.apply(roll.joints, SHAPE, blend)
	local hips = roll.joints:read("Root")
	if hips then
		local turn = CFrame.fromAxisAngle(roll.axis, share * 2 * math.pi)
		roll.joints:write("Root", CFrame.new(0, -SHAPE.drop * blend, 0) * turn * hips)
	end
end

-- `direction` is where the player moves, in the world.
function RollPoseController.play(player: Player, direction: Vector3)
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if not (character and root and root:IsA("BasePart")) then
		return
	end
	local flat = root.CFrame:VectorToObjectSpace(direction) * Vector3.new(1, 0, 1)
	local way = if flat.Magnitude > 1e-3 then flat.Unit else -Vector3.zAxis
	rolls[player] = {
		joints = JointPose.new(character),
		axis = -way:Cross(Vector3.yAxis), -- turns the head toward where it goes
		startedAt = os.clock(),
	}
end

function RollPoseController.init()
	local function onPlayer(player: Player)
		if player == Players.LocalPlayer then
			return -- MovementController plays it
		end
		player:GetAttributeChangedSignal("RolledAt"):Connect(function()
			local character = player.Character
			local root = character and character:FindFirstChild("HumanoidRootPart")
			if root and root:IsA("BasePart") and player:GetAttribute("RolledAt") then
				RollPoseController.play(player, root.AssemblyLinearVelocity)
			end
		end)
	end
	Players.PlayerAdded:Connect(onPlayer)
	for _, player in Players:GetPlayers() do
		onPlayer(player)
	end
	Players.PlayerRemoving:Connect(function(player)
		rolls[player] = nil
	end)
	RunService.PreSimulation:Connect(function()
		for player, roll in rolls do
			update(player, roll)
		end
	end)
end

return RollPoseController
