--!strict
-- Sprint (hold) and crouch (press to switch). Changes your own speed at once and tells the server,
-- which keeps the stamina and has the last word.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local MovementConfig = require(ReplicatedStorage.Shared.Config.MovementConfig)
local MovementRules = require(ReplicatedStorage.Shared.MovementRules)

local PRIORITY = 2000 -- before Roblox's own controls

export type Actions = { sprint: InputAction, crouch: InputAction }

local MovementController = {}

local function createAction(
	context: InputContext,
	name: string,
	keyboard: Enum.KeyCode,
	gamepad: Enum.KeyCode
): InputAction
	local action = Instance.new("InputAction")
	action.Name = name
	for bindingName, keyCode in { KeyboardBinding = keyboard, GamepadBinding = gamepad } do
		local binding = Instance.new("InputBinding")
		binding.Name = bindingName
		binding.KeyCode = keyCode
		binding.Parent = action
	end
	action.Parent = context
	return action
end

function MovementController.init(): Actions
	local player = Players.LocalPlayer
	local remote = ReplicatedStorage:WaitForChild("MoveIntent") :: RemoteEvent

	local context = Instance.new("InputContext")
	context.Name = "MovementContext"
	context.Priority = PRIORITY
	context.Sink = true
	local sprint = createAction(context, "Sprint", Enum.KeyCode.LeftShift, Enum.KeyCode.ButtonL3)
	local crouch = createAction(context, "Crouch", Enum.KeyCode.C, Enum.KeyCode.ButtonB)
	context.Parent = ReplicatedStorage

	local sprinting, crouching = false, false

	local function set(wantsSprint: boolean, wantsCrouch: boolean)
		local up = player:GetAttribute("Down") ~= true
		crouching = wantsCrouch and up
		sprinting = wantsSprint and up and not crouching and player:GetAttribute("Winded") ~= true
		local character = player.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		if humanoid then
			humanoid.WalkSpeed = MovementRules.getSpeed(crouching, sprinting, MovementConfig)
		end
		remote:FireServer(sprinting, crouching)
	end

	sprint.Pressed:Connect(function()
		set(true, false)
	end)
	sprint.Released:Connect(function()
		if sprinting then
			set(false, crouching)
		end
	end)
	crouch.Pressed:Connect(function()
		set(false, not crouching)
	end)
	player:GetAttributeChangedSignal("Winded"):Connect(function()
		if sprinting and player:GetAttribute("Winded") then
			set(false, false)
		end
	end)
	player:GetAttributeChangedSignal("Down"):Connect(function()
		set(false, false)
	end)

	local function onCharacter(character: Model)
		sprinting, crouching = false, false
		local humanoid = character:WaitForChild("Humanoid", 10)
		if humanoid and humanoid:IsA("Humanoid") then
			humanoid.StateChanged:Connect(function(_, state)
				if crouching and state == Enum.HumanoidStateType.Jumping then
					set(false, false) -- jumping stands you up
				end
			end)
		end
	end
	player.CharacterAdded:Connect(onCharacter)
	if player.Character then
		task.spawn(onCharacter, player.Character)
	end

	return { sprint = sprint, crouch = crouch }
end

return MovementController
