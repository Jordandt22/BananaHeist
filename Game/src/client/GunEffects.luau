--!strict
-- What a shot looks and sounds like: a glossy yellow ball (Reference Images/map/banana_gun_ammo.png)
-- that flies to where the shot ended. Only for show. The sounds are stand-ins.
-- It starts at the attachment "Muzzle" in the gun's Handle, or without one at the Handle itself.
local Debris = game:GetService("Debris")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local BALL_SPEED = 160 -- studs per second
local BALL_DIAMETER = 0.5 -- bigger than in the picture, or it is hard to see in flight
local BALL_COLOR = Color3.fromRGB(255, 200, 0)
local SHOT_SOUND = "rbxasset://sounds/Rocket shot.wav"
local SPLAT_SOUND = "rbxasset://sounds/splat.wav"
local HEARD_FROM = 150 -- studs

local GunEffects = {}

local function playSound(position: Vector3, id: string)
	local spot = Instance.new("Attachment")
	spot.WorldPosition = position
	spot.Parent = Workspace.Terrain
	local sound = Instance.new("Sound")
	sound.SoundId = id
	sound.RollOffMaxDistance = HEARD_FROM
	sound.Parent = spot
	sound:Play()
	Debris:AddItem(spot, 3)
end

local function getMuzzle(shooter: Player): Vector3?
	local character = shooter.Character
	local gun = character and character:FindFirstChildOfClass("Tool")
	local handle = gun and gun:FindFirstChild("Handle")
	if not (handle and handle:IsA("BasePart")) then
		return nil
	end
	local muzzle = handle:FindFirstChild("Muzzle")
	return if muzzle and muzzle:IsA("Attachment") then muzzle.WorldPosition else handle.Position
end

function GunEffects.play(shooter: Player, ending: Vector3)
	local muzzle = getMuzzle(shooter)
	if not muzzle then
		return
	end
	playSound(muzzle, SHOT_SOUND)

	local ball = Instance.new("Part")
	ball.Name = "BananaBall"
	ball.Shape = Enum.PartType.Ball
	ball.Size = Vector3.one * BALL_DIAMETER
	ball.Color = BALL_COLOR
	ball.Material = Enum.Material.SmoothPlastic
	ball.Anchored = true
	ball.CanCollide = false
	ball.CanQuery = false
	ball.CanTouch = false
	ball.CFrame = CFrame.new(muzzle)
	ball.Parent = Workspace

	local seconds = (ending - muzzle).Magnitude / BALL_SPEED
	local flight = TweenService:Create(
		ball,
		TweenInfo.new(seconds, Enum.EasingStyle.Linear),
		{ Position = ending }
	)
	flight.Completed:Once(function()
		ball:Destroy()
		playSound(ending, SPLAT_SOUND)
	end)
	flight:Play()
end

return GunEffects
