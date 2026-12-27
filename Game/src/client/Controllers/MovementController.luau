--!strict
-- Sprint (hold; on a touch screen tap to switch), crouch (press to switch) and roll (crouch while
-- sprinting). Changes your own speed at once and tells the server, which keeps the stamina and has the
-- last word.
-- Your own player has the attribute "Sprinting", only on your own client.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local MovementConfig = require(ReplicatedStorage.Shared.Config.MovementConfig)
local MovementRules = require(ReplicatedStorage.Shared.MovementRules)
local RollPoseController = require(script.Parent.RollPoseController)

local BAR_STEP = 0.05 -- the server sends the stamina in steps this large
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

-- Pushes your character along the floor for as long as a roll takes. Walls still stop it.
local function push(root: BasePart, direction: Vector3)
	local spot = Instance.new("Attachment")
	spot.Name = "RollAttachment"
	spot.Parent = root
	local velocity = Instance.new("LinearVelocity")
	velocity.Attachment0 = spot
	velocity.RelativeTo = Enum.ActuatorRelativeTo.World
	velocity.VelocityConstraintMode = Enum.VelocityConstraintMode.Plane
	velocity.PrimaryTangentAxis = Vector3.xAxis
	velocity.SecondaryTangentAxis = Vector3.zAxis
	velocity.PlaneVelocity = Vector2.new(direction.X, direction.Z) * MovementConfig.RollSpeed
	velocity.ForceLimitsEnabled = false
	velocity.Parent = spot
	task.delay(MovementConfig.RollSeconds, spot.Destroy, spot)
end

function MovementController.init(): Actions
	local player = Players.LocalPlayer
	local remote = ReplicatedStorage:WaitForChild("MoveIntent") :: RemoteEvent
	local rollRemote = ReplicatedStorage:WaitForChild("Roll") :: RemoteEvent

	local context = Instance.new("InputContext")
	context.Name = "MovementContext"
	context.Priority = PRIORITY
	context.Sink = true
	local sprint = createAction(context, "Sprint", Enum.KeyCode.LeftShift, Enum.KeyCode.ButtonL3)
	local crouch = createAction(context, "Crouch", Enum.KeyCode.C, Enum.KeyCode.ButtonB)
	context.Parent = ReplicatedStorage

	local sprinting, crouching = false, false
	local switched = false -- sprinting stays on after letting go
	local rolledAt = -math.huge

	local function set(wantsSprint: boolean, wantsCrouch: boolean)
		local up = player:GetAttribute("Down") ~= true
		crouching = wantsCrouch and up
		sprinting = wantsSprint and up and not crouching and player:GetAttribute("Winded") ~= true
		local character = player.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		if humanoid then
			humanoid.WalkSpeed = MovementRules.getSpeed(crouching, sprinting, MovementConfig)
		end
		player:SetAttribute("Sprinting", sprinting)
		remote:FireServer(sprinting, crouching)
	end

	-- Returns whether you rolled. The server checks the same things.
	local function roll(): boolean
		local character = player.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		local root = character and character:FindFirstChild("HumanoidRootPart")
		local share = player:GetAttribute("Stamina")
		if
			not (sprinting and humanoid and root and root:IsA("BasePart"))
			or humanoid.MoveDirection.Magnitude < 1e-3
			or type(share) ~= "number"
			or not MovementRules.canRoll(
				{ share = share - BAR_STEP / 2, winded = player:GetAttribute("Winded") == true },
				os.clock() - rolledAt,
				MovementConfig
			)
		then
			return false
		end
		rolledAt = os.clock()
		rollRemote:FireServer()
		local direction = humanoid.MoveDirection.Unit
		push(root, direction)
		RollPoseController.play(player, direction)
		return true
	end

	sprint.Pressed:Connect(function()
		-- With a thumb on sprint there is none left for crouch, so nobody could roll.
		switched = UserInputService.PreferredInput == Enum.PreferredInput.Touch
		if switched and sprinting then
			set(false, false)
		else
			set(true, false)
		end
	end)
	sprint.Released:Connect(function()
		if sprinting and not switched then
			set(false, crouching)
		end
	end)
	crouch.Pressed:Connect(function()
		local rolling = os.clock() - rolledAt < MovementConfig.RollSeconds
		if not rolling and not roll() then
			set(false, not crouching)
		end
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
		player:SetAttribute("Sprinting", false)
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
