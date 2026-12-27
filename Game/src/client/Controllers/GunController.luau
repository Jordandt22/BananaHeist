--!strict
-- Aiming and firing your own banana gun and bazooka. While you hold one the camera looks over the
-- shoulder, the mouse stays in the middle and the monkey faces where you look. The server decides what a
-- shot hits.
-- The mouse and R2 fire through the Tool. "Aim" takes the gun out or puts it away: by key, controller,
-- the toolbar or a phone button. "Bazooka" does the same for who owns one. Holding the right mouse button
-- has the gun out until you let go. "Shoot" is for the phone button and is on only while a weapon is out.
-- "Reload" is a key and a controller button; shooting with an empty gun reloads too.
-- Sets your own player attribute "InHand" to "Gun", "Bazooka" or empty, for the UI.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Aim = require(ReplicatedStorage.Shared.Aim)
local BazookaConfig = require(ReplicatedStorage.Shared.Config.BazookaConfig)
local GunConfig = require(ReplicatedStorage.Shared.Config.GunConfig)
local BreakGlow = require(script.Parent.Parent.BreakGlow)
local GunEffects = require(script.Parent.Parent.GunEffects)
local GunCrosshair = require(script.Parent.Parent.GunCrosshair)

local TAGS: { [Weapon]: string } = { Gun = "BananaGun", Bazooka = "Bazooka" }
local BREAK_TAG = "Breakable"
local GLOW_TAG = "BazookaOnly"
-- Roblox's own toolbar is off, so these are the only keys for it.
local AIM_KEYS = { Enum.KeyCode.One, Enum.KeyCode.ButtonL1 }
local BAZOOKA_KEYS = { Enum.KeyCode.Three, Enum.KeyCode.DPadUp }
local RELOAD_KEYS = { Enum.KeyCode.R, Enum.KeyCode.DPadDown }
local STEP_NAME = "BananaGunAim"
local AIM_SECONDS = 0.2 -- how often the server hears that you aim at the manager
local BLOCKED_DISTANCE = 2 -- studs between where you look and where the shot would end

local UserGameSettings = UserSettings():GetService("UserGameSettings")

export type Actions = {
	aim: InputAction,
	bazooka: InputAction,
	shoot: InputAction,
	reload: InputAction,
}
type Weapon = "Gun" | "Bazooka"
type Sight = {
	point: Vector3,
	hit: Instance?,
	target: "Guard" | "Manager" | nil,
	blocked: boolean,
}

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

local function getRockets(): number
	local rockets = player:GetAttribute("Rockets")
	return if type(rockets) == "number" then rockets else 0
end

local function isReloading(): boolean
	return player:GetAttribute("ReloadedAt") ~= nil
end

local function getMuzzle(root: BasePart): Vector3
	return root.Position + Vector3.yAxis * GunConfig.MuzzleHeight
end

-- What is in the middle of the screen, and whether a shot from the monkey would get there.
local function look(root: BasePart, range: number): Sight
	local camera = Workspace.CurrentCamera.CFrame
	local muzzle = getMuzzle(root)
	-- Start level with the monkey, not at the camera: a wall behind you is not in the way.
	local ahead = math.max((muzzle - camera.Position):Dot(camera.LookVector), 0)
	local point = Aim.cast(camera.Position + camera.LookVector * ahead, camera.LookVector, range)
	local ending, hit = Aim.cast(muzzle, point - muzzle, range)
	local guard = Aim.findTagged(hit, "Guard")
	return {
		point = point,
		hit = hit,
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
	local bazookaRemote = ReplicatedStorage:WaitForChild("BazookaShot") :: RemoteEvent
	local reloadRemote = ReplicatedStorage:WaitForChild("ReloadGun") :: RemoteEvent
	local aimRemote = ReplicatedStorage:WaitForChild("BananaGunAim") :: UnreliableRemoteEvent
	local crosshair = GunCrosshair.new(player:WaitForChild("PlayerGui") :: PlayerGui)
	local held: Tool? = nil
	local weapon: Weapon = "Gun" -- which one that is
	local context = Instance.new("InputContext")
	context.Name = "GunContext"
	local actions: Actions = {
		aim = createAction(context, "Aim"),
		bazooka = createAction(context, "Bazooka"),
		shoot = createAction(context, "Shoot"),
		reload = createAction(context, "Reload"),
	}
	local function bind(action: InputAction, keys: { Enum.KeyCode })
		for _, keyCode in keys do
			local binding = Instance.new("InputBinding")
			binding.KeyCode = keyCode
			binding.Parent = action
		end
	end
	bind(actions.aim, AIM_KEYS)
	bind(actions.bazooka, BAZOOKA_KEYS)
	bind(actions.reload, RELOAD_KEYS)
	local hold = createAction(context, "HoldAim")
	local holdBinding = Instance.new("InputBinding")
	holdBinding.KeyCode = Enum.KeyCode.MouseRightButton
	holdBinding.Parent = hold
	local raised = false -- the right mouse button took it out
	actions.shoot.Enabled = false
	context.Parent = ReplicatedStorage
	local readyAt: { [Weapon]: number } = { Gun = 0, Bazooka = 0 }
	local nextAimAt = 0

	local function setCameraOffset(offset: Vector3)
		local character = player.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		if humanoid then
			humanoid.CameraOffset = offset
		end
	end

	local function getRange(): number
		return if weapon == "Bazooka" then BazookaConfig.Range else GunConfig.Range
	end

	local function step()
		local root = getRoot()
		if not root then
			return
		end
		UserInputService.MouseBehavior = Enum.MouseBehavior.LockCenter
		UserGameSettings.RotationType = Enum.RotationType.CameraRelative
		local now = os.clock()
		local sight = look(root, getRange())
		if weapon == "Bazooka" then
			local waiting = now < readyAt.Bazooka or getRockets() == 0
			crosshair:showBazooka(Aim.findTagged(sight.hit, BREAK_TAG) ~= nil, waiting)
			BreakGlow.show(if waiting then nil else Aim.findTagged(sight.hit, GLOW_TAG))
		else
			crosshair:show(
				sight.target ~= nil,
				sight.blocked,
				now < readyAt.Gun or isEmpty() or isReloading()
			)
		end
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
		BreakGlow.show(nil)
		player:SetAttribute("InHand", nil)
		setCameraOffset(Vector3.zero)
		UserInputService.MouseBehavior = Enum.MouseBehavior.Default
		UserInputService.MouseIconEnabled = true
		UserGameSettings.RotationType = Enum.RotationType.MovementRelative
	end

	local function takeOut(tool: Tool, kind: Weapon)
		putAway()
		held, weapon = tool, kind
		player:SetAttribute("InHand", kind)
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
			or now < readyAt[weapon]
			or Workspace:GetAttribute("HeistState") ~= "Playing"
		then
			return
		end
		local muzzle = getMuzzle(root)
		local range = getRange()
		if weapon == "Bazooka" then
			if getRockets() > 0 then
				readyAt.Bazooka = now + BazookaConfig.ShotSeconds
				local point = look(root, range).point
				bazookaRemote:FireServer(point)
				GunEffects.playRocket(player, muzzle, (Aim.cast(muzzle, point - muzzle, range)))
			end
			return
		end
		if isReloading() then
			return
		end
		if isEmpty() then
			reloadRemote:FireServer()
			return
		end
		readyAt.Gun = now + GunConfig.ShotSeconds
		local point = look(root, range).point
		shotRemote:FireServer(point)
		-- Shown at once, like the rocket; the server only decides what it did.
		GunEffects.play(player, (Aim.cast(muzzle, point - muzzle, range)))
	end

	local function onWeapon(gun: Instance, kind: Weapon)
		if
			not gun:IsA("Tool")
			or not (gun:IsDescendantOf(player) or gun.Parent == player.Character)
		then
			return -- someone else's
		end
		gun.Equipped:Connect(function()
			takeOut(gun, kind)
		end)
		local function onGone()
			if held == gun then -- not when it was swapped for the other weapon
				putAway()
			end
		end
		gun.Unequipped:Connect(onGone)
		gun.Destroying:Connect(onGone)
		gun.Activated:Connect(function()
			-- With a shoot button, a tap on the screen only looks around.
			local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
			if not (touch and hasButton(actions.shoot)) then
				shoot()
			end
		end)
	end
	for kind, tag in TAGS do
		CollectionService:GetInstanceAddedSignal(tag):Connect(function(tool)
			onWeapon(tool, kind)
		end)
		for _, tool in CollectionService:GetTagged(tag) do
			onWeapon(tool, kind)
		end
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
	actions.reload.Pressed:Connect(function()
		reloadRemote:FireServer()
	end)
	local function getHumanoid(): Humanoid?
		local character = player.Character
		return if character then character:FindFirstChildOfClass("Humanoid") else nil
	end

	local function lower()
		raised = false
		local humanoid = getHumanoid()
		if humanoid then
			humanoid:UnequipTools()
		end
	end

	local function raise(kind: Weapon): boolean
		local humanoid = getHumanoid()
		local backpack = player:FindFirstChildOfClass("Backpack")
		if not (humanoid and backpack) or player:GetAttribute("Down") then
			return false
		end
		for _, tool in backpack:GetChildren() do
			if tool:IsA("Tool") and tool:HasTag(TAGS[kind]) then
				humanoid:EquipTool(tool)
				return true
			end
		end
		return false
	end

	local function toggle(kind: Weapon)
		if held and weapon == kind then
			lower()
		elseif raise(kind) then
			raised = false -- letting go of the mouse button does not put this one away
		end
	end
	actions.aim.Pressed:Connect(function()
		toggle("Gun")
	end)
	actions.bazooka.Pressed:Connect(function()
		toggle("Bazooka")
	end)
	hold.Pressed:Connect(function()
		if not held then
			raised = true
			raise("Gun")
		end
	end)
	hold.Released:Connect(function()
		if raised then
			lower()
		end
	end)

	shotRemote.OnClientEvent:Connect(function(shooter: Player, ending: Vector3)
		if shooter ~= player then
			GunEffects.play(shooter, ending)
		end
	end)
	bazookaRemote.OnClientEvent:Connect(function(shooter: Player, from: Vector3, ending: Vector3)
		if shooter ~= player then
			GunEffects.playRocket(shooter, from, ending)
		end
	end)
	return actions
end

return GunController
