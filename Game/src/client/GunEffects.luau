--!strict
-- What shots look and sound like. The banana gun: a glossy yellow ball
-- (Reference Images/map/banana_gun_ammo.png) that flies to where the shot ended. The guards' gun: a
-- slower bullet that stops at the player it hits. Only for show. The sounds are stand-ins.
-- The ball starts at the attachment "Muzzle" in the gun's Handle, or without one at the Handle itself.
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local GuardWeaponConfig = require(ReplicatedStorage.Shared.Config.GuardWeaponConfig)

type Shot = {
	name: string,
	speed: number, -- studs per second
	size: Vector3,
	shape: Enum.PartType,
	color: Color3,
	material: Enum.Material,
	sound: string,
	pitch: number,
}

local BALL: Shot = {
	name = "BananaBall",
	speed = 160,
	size = Vector3.one * 0.5, -- bigger than in the picture, or it is hard to see in flight
	shape = Enum.PartType.Ball,
	color = Color3.fromRGB(255, 200, 0),
	material = Enum.Material.SmoothPlastic,
	sound = "rbxasset://sounds/Rocket shot.wav",
	pitch = 1,
}
local BULLET: Shot = {
	name = "Bullet",
	speed = GuardWeaponConfig.BulletSpeed,
	size = Vector3.new(0.9, 0.22, 0.22), -- a cylinder lies along X; long, or it is hard to see
	shape = Enum.PartType.Cylinder,
	color = Color3.fromRGB(150, 84, 48),
	material = Enum.Material.Metal,
	sound = "rbxasset://sounds/Rocket shot.wav",
	pitch = 1.7,
}
local SPLAT_SOUND = "rbxasset://sounds/splat.wav"
local HEARD_FROM = 150 -- studs

local GunEffects = {}

local function playSound(position: Vector3, id: string, pitch: number)
	local spot = Instance.new("Attachment")
	spot.WorldPosition = position
	spot.Parent = Workspace.Terrain
	local sound = Instance.new("Sound")
	sound.SoundId = id
	sound.PlaybackSpeed = pitch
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

local function isAtPlayer(position: Vector3): boolean
	for _, player in Players:GetPlayers() do
		local character = player.Character
		local root = character and character:FindFirstChild("HumanoidRootPart")
		if
			root
			and root:IsA("BasePart")
			and player:GetAttribute("Down") ~= true
			and (root.Position - position).Magnitude <= GuardWeaponConfig.BulletRadius
		then
			return true
		end
	end
	return false
end

local function launch(shot: Shot, muzzle: Vector3, ending: Vector3): (Part, Tween)
	playSound(muzzle, shot.sound, shot.pitch)
	local ball = Instance.new("Part")
	ball.Name = shot.name
	ball.Shape = shot.shape
	ball.Size = shot.size
	ball.Color = shot.color
	ball.Material = shot.material
	ball.Anchored = true
	ball.CanCollide = false
	ball.CanQuery = false
	ball.CanTouch = false
	ball.CFrame = CFrame.lookAt(muzzle, ending) * CFrame.Angles(0, math.pi / 2, 0)
	ball.Parent = Workspace

	local seconds = (ending - muzzle).Magnitude / shot.speed
	local flight = TweenService:Create(
		ball,
		TweenInfo.new(seconds, Enum.EasingStyle.Linear),
		{ Position = ending }
	)
	flight.Completed:Once(function()
		playSound(ball.Position, SPLAT_SOUND, 1)
		ball:Destroy()
	end)
	flight:Play()
	return ball, flight
end

function GunEffects.play(shooter: Player, ending: Vector3)
	local muzzle = getMuzzle(shooter)
	if muzzle then
		launch(BALL, muzzle, ending)
	end
end

function GunEffects.playBullet(muzzle: Vector3, ending: Vector3)
	local bullet, flight = launch(BULLET, muzzle, ending)
	bullet:GetPropertyChangedSignal("Position"):Connect(function()
		if isAtPlayer(bullet.Position) then
			flight:Cancel() -- completes it here
		end
	end)
end

return GunEffects
