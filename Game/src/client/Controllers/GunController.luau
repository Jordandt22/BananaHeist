--!strict
-- Aiming and firing your own banana gun. While you hold it the camera looks over the shoulder, the
-- mouse stays in the middle and the monkey faces where you look. The server decides what a shot hits.
-- The mouse and R2 fire through the Tool. "Aim" takes the gun out or puts it away: by key, controller,
-- the toolbar or a phone button. "Shoot" is for the phone button and is on only while the gun is out.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Aim = require(ReplicatedStorage.Shared.Aim)
local GunConfig = require(ReplicatedStorage.Shared.Config.GunConfig)
local GunEffects = require(script.Parent.Parent.GunEffects)
local GunCrosshair = require(script.Parent.Parent.GunCrosshair)

local GUN_TAG = "BananaGun"
-- Roblox's own toolbar is off, so these are the only keys for it.
local AIM_KEYS = { Enum.KeyCode.One, Enum.KeyCode.ButtonL1 }
local STEP_NAME = "BananaGunAim"
local AIM_SECONDS = 0.2 -- how often the server hears that you aim at the manager
local BLOCKED_DISTANCE = 2 -- studs between where you look and where the shot would end

local UserGameSettings = UserSettings():GetService("UserGameSettings")

export type Actions = { aim: InputAction, shoot: InputAction }
type Sight = { point: Vector3, target: "Guard" | "Manager" | nil, blocked: boolean }

local GunController = {}

local player = Players.LocalPlayer

local function createAction(context: InputContext, name: string): InputAction
	local action = Instance.new("InputAction")
	action.Name = name
	action.Parent = context
	return action
end

-- Whether an on-screen button presses this action.
local function hasButton(action: InputAction): boolean
	for _, binding in action:GetChildren() do
		if binding:IsA("InputBinding") and binding.UIButton then
			return true
		end
	end
	return false
end

local function getRoot(): BasePart?
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	return if root and root:IsA("BasePart") then root else nil
end

local function isEmpty(): boolean
	return player:GetAttribute("Ammo") == 0
end

local function getMuzzle(root: BasePart): Vector3
	return root.Position + Vector3.yAxis * GunConfig.MuzzleHeight
end

-- What is in the middle of the screen, and whether a shot from the monkey would get there.
local function look(root: BasePart): Sight
	local camera = Workspace.CurrentCamera.CFrame
	local muzzle = getMuzzle(root)
	-- Start level with the monkey, not at the camera: a wall behind you is not in the way.
	local ahead = math.max((muzzle - camera.Position):Dot(camera.LookVector), 0)
	local point =
		Aim.cast(camera.Position + camera.LookVector * ahead, camera.LookVector, GunConfig.Range)
	local ending, hit = Aim.cast(muzzle, point - muzzle, GunConfig.Range)
	local guard = Aim.findTagged(hit, "Guard")
	return {
		point = point,
		target = if guard and guard:GetAttribute("GuardState") ~= "Down"
			then "Guard"
			elseif
				Aim.findTagged(hit, "Manager")
				and (ending - muzzle).Magnitude <= GunConfig.HandsUpRange
			then "Manager"
			else nil,
		blocked = (ending - muzzle).Magnitude < (point - muzzle).Magnitude - BLOCKED_DISTANCE,
	}
end

function GunController.init(): Actions
	local shotRemote = ReplicatedStorage:WaitForChild("BananaGunShot") :: RemoteEvent
	local aimRemote = ReplicatedStorage:WaitForChild("BananaGunAim") :: UnreliableRemoteEvent
	local crosshair = GunCrosshair.new(player:WaitForChild("PlayerGui") :: PlayerGui)
	local held: Tool? = nil
	local context = Instance.new("InputContext")
	context.Name = "GunContext"
	local actions: Actions =
		{ aim = createAction(context, "Aim"), shoot = createAction(context, "Shoot") }
	for _, keyCode in AIM_KEYS do
		local binding = Instance.new("InputBinding")
		binding.KeyCode = keyCode
		binding.Parent = actions.aim
	end
	actions.shoot.Enabled = false
	context.Parent = ReplicatedStorage
	local readyAt, nextAimAt = 0, 0

	local function setCameraOffset(offset: Vector3)
		local character = player.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		if humanoid then
			humanoid.CameraOffset = offset
		end
	end

	local function step()
		local root = getRoot()
		if not root then
			return
		end
		UserInputService.MouseBehavior = Enum.MouseBehavior.LockCenter
		UserGameSettings.RotationType = Enum.RotationType.CameraRelative
		local sight = look(root)
		local now = os.clock()
		crosshair:show(sight.target ~= nil, sight.blocked, now < readyAt or isEmpty())
		if sight.target == "Manager" and now >= nextAimAt then
			nextAimAt = now + AIM_SECONDS
			aimRemote:FireServer(sight.point)
		end
	end

	local function putAway()
		if not held then
			return
		end
		held = nil
		actions.shoot.Enabled = false
		RunService:UnbindFromRenderStep(STEP_NAME)
		crosshair:hide()
		setCameraOffset(Vector3.zero)
		UserInputService.MouseBehavior = Enum.MouseBehavior.Default
		UserInputService.MouseIconEnabled = true
		UserGameSettings.RotationType = Enum.RotationType.MovementRelative
	end

	local function takeOut(gun: Tool)
		putAway()
		held = gun
		actions.shoot.Enabled = true
		setCameraOffset(GunConfig.CameraOffset)
		UserInputService.MouseIconEnabled = false
		RunService:BindToRenderStep(STEP_NAME, Enum.RenderPriority.Camera.Value + 1, step)
	end

	local function shoot()
		local root = getRoot()
		local now = os.clock()
		if
			not (root and held)
			or now < readyAt
			or isEmpty()
			or Workspace:GetAttribute("HeistState") ~= "Playing"
		then
			return
		end
		readyAt = now + GunConfig.ReloadSeconds
		local point = look(root).point
		shotRemote:FireServer(point)
		-- Shown at once; the server only decides what it did.
		local muzzle = getMuzzle(root)
		GunEffects.play(player, (Aim.cast(muzzle, point - muzzle, GunConfig.Range)))
	end

	local function onGun(gun: Instance)
		if
			not gun:IsA("Tool")
			or not (gun:IsDescendantOf(player) or gun.Parent == player.Character)
		then
			return -- someone else's
		end
		gun.Equipped:Connect(function()
			takeOut(gun)
		end)
		gun.Unequipped:Connect(putAway)
		gun.Destroying:Connect(function()
			if held == gun then
				putAway()
			end
		end)
		gun.Activated:Connect(function()
			-- With a shoot button, a tap on the screen only looks around.
			local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
			if not (touch and hasButton(actions.shoot)) then
				shoot()
			end
		end)
	end
	CollectionService:GetInstanceAddedSignal(GUN_TAG):Connect(onGun)
	for _, gun in CollectionService:GetTagged(GUN_TAG) do
		onGun(gun)
	end
	player.CharacterRemoving:Connect(putAway)

	local function onCharacter(character: Model)
		local humanoid = character:WaitForChild("Humanoid") :: Humanoid
		humanoid.Died:Connect(putAway) -- the gun stays in the hand until the respawn
	end
	player.CharacterAdded:Connect(onCharacter)
	if player.Character then
		task.spawn(onCharacter, player.Character)
	end

	actions.shoot.Pressed:Connect(shoot)
	actions.aim.Pressed:Connect(function()
		local character = player.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		local backpack = player:FindFirstChildOfClass("Backpack")
		if not (humanoid and backpack) or player:GetAttribute("Down") then
			return
		end
		if held then
			humanoid:UnequipTools()
			return
		end
		for _, tool in backpack:GetChildren() do
			if tool:IsA("Tool") and tool:HasTag(GUN_TAG) then
				humanoid:EquipTool(tool)
				return
			end
		end
	end)

	shotRemote.OnClientEvent:Connect(function(shooter: Player, ending: Vector3)
		if shooter ~= player then
			GunEffects.play(shooter, ending)
		end
	end)
	return actions
end

return GunController
