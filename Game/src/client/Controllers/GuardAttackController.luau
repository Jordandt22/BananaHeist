--!strict
-- Shows guards attacking: the arm that holds the baton or the gun, the wind-up before a swing, and the
-- bullets. Stand-in poses until there are animations.
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local GunEffects = require(script.Parent.Parent.GunEffects)
local JointPose = require(script.Parent.Parent.JointPose)

local GUARD_TAG = "Guard"
local SHOULDER, ELBOW = "RightShoulder", "RightElbow"
local BLEND_SECONDS = 0.15 -- to change pose
local STRIKE_SECONDS = 0.08
local STRIKE_HOLD_SECONDS = 0.4 -- the arm stays down after a swing
local EARLY_SECONDS = 0.1 -- a swing that stops this near its end has landed

type Arm = { shoulder: number, elbow: number, out: number } -- degrees forward and up, and to the side
type Pose = {
	joints: JointPose.JointPose,
	shoulder: number,
	elbow: number,
	out: number,
	blend: number,
	swingAt: number?, -- server time
	struckAt: number?,
}

local BATON: Arm = { shoulder = 30, elbow = 70, out = 0 }
local WIND_UP: Arm = { shoulder = 175, elbow = 45, out = 10 } -- else the tall guard hits his ear
local STRIKE: Arm = { shoulder = 55, elbow = 5, out = 0 }
local GUN: Arm = { shoulder = 90, elbow = 0, out = 0 }

local GuardAttackController = {}

local poses: { [Instance]: Pose } = {}

-- Which arm pose a guard should have now, and how fast it gets there.
local function choose(guard: Instance, pose: Pose, now: number): (Arm?, number)
	local swingAt = guard:GetAttribute("SwingAt") :: number?
	if pose.swingAt and not swingAt then
		pose.struckAt = if now >= pose.swingAt - EARLY_SECONDS then now else nil
	end
	pose.swingAt = swingAt
	if swingAt then
		return WIND_UP, BLEND_SECONDS
	end
	if pose.struckAt and now - pose.struckAt < STRIKE_HOLD_SECONDS then
		return STRIKE, STRIKE_SECONDS
	end
	local weapon = guard:GetAttribute("Weapon")
	return if weapon == "Gun" then GUN elseif weapon == "Baton" then BATON else nil, BLEND_SECONDS
end

local function update(guard: Model, pose: Pose, dt: number)
	local arm, seconds = choose(guard, pose, Workspace:GetServerTimeNow())
	local share = math.min(dt / seconds, 1)
	pose.blend = math.clamp(pose.blend + (if arm then share else -share), 0, 1)
	if arm then
		pose.shoulder += (arm.shoulder - pose.shoulder) * share
		pose.elbow += (arm.elbow - pose.elbow) * share
		pose.out += (arm.out - pose.out) * share
	end
	if pose.blend == 0 then
		return
	end
	local wanted: { [string]: CFrame } = {
		[SHOULDER] = CFrame.Angles(math.rad(pose.shoulder), 0, math.rad(pose.out)),
		[ELBOW] = CFrame.Angles(math.rad(pose.elbow), 0, 0),
	}
	for name, transform in wanted do
		local animated = pose.joints:read(name)
		if animated then
			pose.joints:write(name, animated:Lerp(transform, pose.blend))
		end
	end
end

function GuardAttackController.init()
	local guardShot = ReplicatedStorage:WaitForChild("GuardShot") :: RemoteEvent
	guardShot.OnClientEvent:Connect(function(_guard: Model?, from: Vector3, ending: Vector3)
		GunEffects.playBullet(from, ending)
	end)

	CollectionService:GetInstanceRemovedSignal(GUARD_TAG):Connect(function(guard)
		poses[guard] = nil
	end)
	RunService.PreSimulation:Connect(function(dt)
		for _, guard in CollectionService:GetTagged(GUARD_TAG) do
			if not guard:IsA("Model") then
				continue
			end
			local pose = poses[guard]
			if not pose and guard:GetAttribute("Weapon") then
				pose = {
					joints = JointPose.new(guard),
					shoulder = BATON.shoulder,
					elbow = BATON.elbow,
					out = BATON.out,
					blend = 0,
					swingAt = nil,
					struckAt = nil,
				}
				poses[guard] = pose
			end
			if pose then
				update(guard, pose, dt)
			end
		end
	end)
end

return GuardAttackController
