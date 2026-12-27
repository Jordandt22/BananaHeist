--!strict
-- What shots look and sound like. The bazooka: its rocket flies off and blows up. The banana gun: a glossy yellow ball
-- (Reference Images/map/banana_gun_ammo.png) that flies to where the shot ended. The guards' gun: a
-- slower bullet that stops at the player it hits. Only for show. The sounds are stand-ins.
-- The ball starts at the attachment "Muzzle" in the gun's Handle, or without one at the Handle itself.
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local BazookaConfig = require(ReplicatedStorage.Shared.Config.BazookaConfig)
local GuardWeaponConfig = require(ReplicatedStorage.Shared.Config.GuardWeaponConfig)
local GunConfig = require(ReplicatedStorage.Shared.Config.GunConfig)
local MovementConfig = require(ReplicatedStorage.Shared.Config.MovementConfig)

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
	speed = GunConfig.BallSpeed,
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
local BLAST_SOUND = "rbxasset://sounds/impact_explosion_03.mp3"
local ROCKET_PITCH = 0.6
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

local function isRolling(player: Player): boolean
	local rolledAt = player:GetAttribute("RolledAt")
	return type(rolledAt) == "number"
		and Workspace:GetServerTimeNow() - rolledAt < MovementConfig.RollSeconds
end

local function isAtPlayer(position: Vector3): boolean
	for _, player in Players:GetPlayers() do
		local character = player.Character
		local root = character and character:FindFirstChild("HumanoidRootPart")
		if
			root
			and root:IsA("BasePart")
			and player:GetAttribute("Down") ~= true
			and not isRolling(player)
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

local function blowUp(place: Vector3)
	playSound(place, BLAST_SOUND, 1)
	local explosion = Instance.new("Explosion")
	explosion.BlastPressure = 0 -- only the picture; the server decides what it does
	explosion.DestroyJointRadiusPercent = 0
	explosion.ExplosionType = Enum.ExplosionType.NoCraters
	explosion.BlastRadius = BazookaConfig.BlastRadius
	explosion.Position = place
	explosion.Parent = Workspace
end

-- A copy of the rocket in the shooter's bazooka flies to where the shot ends. `from` is where the server
-- has it start, which sets how long it flies.
function GunEffects.playRocket(shooter: Player, from: Vector3, ending: Vector3)
	local seconds = (ending - from).Magnitude / BazookaConfig.RocketSpeed
	local character = shooter.Character
	local bazooka = character and character:FindFirstChildOfClass("Tool")
	local loaded = bazooka and bazooka:FindFirstChild("Rocket")
	local start = getMuzzle(shooter)
	if not (loaded and loaded:IsA("BasePart") and start) then
		task.delay(seconds, blowUp, ending) -- a shooter too far away to be loaded
		return
	end
	playSound(start, BALL.sound, ROCKET_PITCH)
	local muzzle = (bazooka :: Instance):FindFirstChild("Muzzle", true)
	local ahead = if muzzle and muzzle:IsA("Attachment") then muzzle.WorldCFrame else loaded.CFrame
	local offset = ahead:ToObjectSpace(loaded.CFrame).Rotation -- a mesh can point any way
	local aimed = CFrame.lookAt(Vector3.zero, ending - start) * offset
	local rocket = loaded:Clone()
	rocket:ClearAllChildren()
	for _, look in loaded:GetChildren() do
		if look:IsA("SurfaceAppearance") then
			look:Clone().Parent = rocket
		end
	end
	rocket.Transparency = 0
	rocket.Anchored = true
	rocket.CFrame = aimed + start
	rocket.Parent = Workspace
	local flight = TweenService:Create(
		rocket,
		TweenInfo.new(seconds, Enum.EasingStyle.Linear),
		{ Position = ending }
	)
	flight.Completed:Once(function()
		rocket:Destroy()
		blowUp(ending)
	end)
	flight:Play()
end

return GunEffects
