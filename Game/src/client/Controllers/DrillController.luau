--!strict
-- Shows the vault drill: the arm that holds it, the spinning bit, sparks, heat and sound. Also shows the
-- driller the "Cool it!" button while cooling works. The pose, the effects and the sounds are stand-ins.
local CollectionService = game:GetService("CollectionService")
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local DrillConfig = require(ReplicatedStorage.Shared.Config.DrillConfig)
local DrillRules = require(ReplicatedStorage.Shared.DrillRules)
local JointPose = require(script.Parent.Parent.JointPose)

local ARM: { [string]: CFrame } = {
	RightShoulder = CFrame.Angles(math.rad(90), 0, 0), -- lower, and the drill touches the monkey's cheek
	RightElbow = CFrame.identity,
	RightWrist = CFrame.identity,
}
local BLEND_SECONDS = 0.15
local BIT_TURNS_PER_SECOND = 7
local DRILL_SOUND = "rbxasset://sounds/Rocket whoosh 01.wav"
local COOL_SOUND = "rbxasset://sounds/impact_water.mp3"
local OVERHEAT_SOUND = "rbxasset://sounds/Rocket shot.wav"
local HOT_COLOR = Color3.fromRGB(255, 70, 20)
local SMOKE_PUFF = 40 -- when it overheats

type View = {
	player: Player,
	character: Model,
	joints: JointPose.JointPose,
	blend: number,
	drill: Model?,
	bitWeld: Weld?,
	bitRest: CFrame,
	glow: Highlight?,
	smoke: ParticleEmitter?,
	hum: Sound?,
}

local DrillController = {}

local view: View? = nil -- the last one who drilled

local function createSmoke(parent: Instance): ParticleEmitter
	local smoke = Instance.new("ParticleEmitter")
	smoke.Texture = "rbxasset://textures/particles/smoke_main.dds"
	smoke.Color = ColorSequence.new(Color3.fromRGB(120, 120, 125))
	smoke.Size = NumberSequence.new(0.4, 1.6)
	smoke.Transparency = NumberSequence.new(0.4, 1)
	smoke.Lifetime = NumberRange.new(0.8, 1.4)
	smoke.Speed = NumberRange.new(1.5, 2.5)
	smoke.Acceleration = Vector3.yAxis * 2
	smoke.SpreadAngle = Vector2.new(25, 25)
	smoke.EmissionDirection = Enum.NormalId.Top
	smoke.Rate = 0
	smoke.Parent = parent
	return smoke
end

local function createSparks(parent: Instance)
	local sparks = Instance.new("ParticleEmitter")
	sparks.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	sparks.Color = ColorSequence.new(Color3.fromRGB(255, 210, 90))
	sparks.LightEmission = 1
	sparks.Size = NumberSequence.new(0.25, 0)
	sparks.Lifetime = NumberRange.new(0.2, 0.4)
	sparks.Speed = NumberRange.new(5, 9)
	sparks.Acceleration = Vector3.yAxis * -25
	sparks.SpreadAngle = Vector2.new(60, 60)
	sparks.EmissionDirection = Enum.NormalId.Back -- away from the door
	sparks.Rate = 45
	sparks.Parent = parent
end

local function playSound(parent: Instance, id: string, volume: number)
	local sound = Instance.new("Sound")
	sound.SoundId = id
	sound.Volume = volume
	sound.Parent = parent
	sound:Play()
	Debris:AddItem(sound, 3)
end

-- The drill arrives a moment after the attribute that says someone drills.
local function dress(current: View)
	local drill = current.character:FindFirstChild("Drill")
	if not (drill and drill:IsA("Model") and drill.PrimaryPart) or current.drill == drill then
		return
	end
	current.drill = drill
	local bit = drill:FindFirstChild("Bit")
	local tip = Instance.new("Attachment")
	if bit and bit:IsA("BasePart") then
		tip.Position = Vector3.zAxis * -bit.Size.Z / 2
		tip.Parent = bit
		local weld = bit:FindFirstChild("BitWeld")
		if weld and weld:IsA("Weld") then
			current.bitWeld = weld
			current.bitRest = weld.C0
		end
	else
		tip.Parent = drill.PrimaryPart
	end
	createSparks(tip)
	current.smoke = createSmoke(tip)

	local glow = Instance.new("Highlight")
	glow.FillColor = HOT_COLOR
	glow.FillTransparency = 1
	glow.OutlineTransparency = 1
	glow.DepthMode = Enum.HighlightDepthMode.Occluded
	glow.Parent = drill
	current.glow = glow

	local hum = Instance.new("Sound")
	hum.SoundId = DRILL_SOUND
	hum.Looped = true
	hum.Volume = 0.6
	hum.RollOffMaxDistance = 120
	hum.Parent = drill.PrimaryPart
	hum:Play()
	current.hum = hum
end

local function getSecondsHot(): number?
	local coldAt = Workspace:GetAttribute("DrillColdAt")
	return if type(coldAt) == "number" then Workspace:GetServerTimeNow() - coldAt else nil
end

local function showDrilling(current: View, dt: number)
	dress(current)
	local heat = DrillRules.getHeat(getSecondsHot() or 0, DrillConfig)
	if current.bitWeld then
		local angle = os.clock() * BIT_TURNS_PER_SECOND * 2 * math.pi
		current.bitWeld.C0 = current.bitRest * CFrame.Angles(0, 0, -angle % (2 * math.pi))
	end
	if current.glow then
		current.glow.FillTransparency = 1 - 0.7 * heat ^ 2
	end
	if current.smoke then
		current.smoke.Rate = if heat >= DrillConfig.CoolFrom then 25 else 0
	end
	if current.hum then
		current.hum.PlaybackSpeed = 1.3 + 0.7 * heat
	end
	current.blend = math.min(current.blend + dt / BLEND_SECONDS, 1)
end

local function pose(current: View)
	for name, wanted in ARM do
		local animated = current.joints:read(name)
		if animated then
			current.joints:write(name, animated:Lerp(wanted, current.blend))
		end
	end
end

local function updateCoolPrompt(driller: Player)
	local character = driller.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local prompt = root and root:FindFirstChild("CoolDrill")
	if prompt and prompt:IsA("ProximityPrompt") then
		local seconds = getSecondsHot()
		prompt.Enabled = driller == Players.LocalPlayer
			and seconds ~= nil
			and DrillRules.shouldCool(seconds, DrillConfig)
	end
end

local function update(dt: number)
	local userId = Workspace:GetAttribute("DrillUserId")
	local driller = if type(userId) == "number" then Players:GetPlayerByUserId(userId) else nil
	local character = driller and driller.Character
	if driller and character then
		if not view or view.character ~= character then
			view = {
				player = driller,
				character = character,
				joints = JointPose.new(character),
				blend = 0,
				drill = nil,
				bitWeld = nil,
				bitRest = CFrame.identity,
				glow = nil,
				smoke = nil,
				hum = nil,
			}
		end
		updateCoolPrompt(driller)
	end
	local current = view
	if not current then
		return
	end
	if current.character == character then
		showDrilling(current, dt)
	else
		current.blend -= dt / BLEND_SECONDS
	end
	if current.blend <= 0 or not current.character.Parent then
		view = nil
		return
	end
	pose(current)
end

-- The body keeps facing the door while the camera looks around.
local function holdStill()
	local player = Players.LocalPlayer
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if humanoid then
		humanoid.AutoRotate = player:GetAttribute("Drilling") ~= true
	end
end

local function puff()
	if Workspace:GetAttribute("DrillState") ~= "Overheated" then
		return
	end
	for _, spot in CollectionService:GetTagged("DrillSpot") do
		if spot:IsA("BasePart") then
			local smoke = createSmoke(spot)
			smoke:Emit(SMOKE_PUFF)
			Debris:AddItem(smoke, 3)
			playSound(spot, OVERHEAT_SOUND, 0.8)
		end
	end
end

function DrillController.init()
	Players.LocalPlayer:GetAttributeChangedSignal("Drilling"):Connect(holdStill)
	Workspace:GetAttributeChangedSignal("DrillState"):Connect(puff)
	local wasColdAt: number? = nil
	Workspace:GetAttributeChangedSignal("DrillColdAt"):Connect(function()
		local coldAt = Workspace:GetAttribute("DrillColdAt") :: number?
		if coldAt and wasColdAt and view and view.drill and view.drill.PrimaryPart then
			playSound(view.drill.PrimaryPart, COOL_SOUND, 0.7)
		end
		wasColdAt = coldAt
	end)
	RunService.PreSimulation:Connect(update)
end

return DrillController
