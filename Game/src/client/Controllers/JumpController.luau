--!strict
-- The action behind our own jump button on a touch screen. Once a button is bound to it, Roblox's own
-- jump button is hidden. Keyboard and controller keep Roblox's jump.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local JumpController = {}

local player = Players.LocalPlayer

local function jump()
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if
		humanoid
		and humanoid.FloorMaterial ~= Enum.Material.Air
		and not player:GetAttribute("Down")
	then
		-- Humanoid.Jump would be switched off again by Roblox's own controls in the same frame.
		humanoid:ChangeState(Enum.HumanoidStateType.Jumping)
	end
end

local function hideRobloxButton()
	local playerGui = player:WaitForChild("PlayerGui")
	local function hide(button: Instance)
		if button.Name == "JumpButton" and button:IsA("GuiObject") then
			button.Visible = false
			button:GetPropertyChangedSignal("Visible"):Connect(function()
				button.Visible = false -- Roblox's controls show it again
			end)
		end
	end
	local function watch(gui: Instance)
		if gui.Name == "TouchGui" then
			gui.DescendantAdded:Connect(hide)
			for _, button in gui:GetDescendants() do
				hide(button)
			end
		end
	end
	playerGui.ChildAdded:Connect(watch)
	for _, gui in playerGui:GetChildren() do
		watch(gui)
	end
end

function JumpController.init(): InputAction
	local context = Instance.new("InputContext")
	context.Name = "JumpContext"
	local action = Instance.new("InputAction")
	action.Name = "Jump"
	action.Pressed:Connect(jump)
	local hidden = false
	action.ChildAdded:Connect(function(binding)
		if not hidden and binding:IsA("InputBinding") and binding.UIButton then
			hidden = true
			task.spawn(hideRobloxButton)
		end
	end)
	action.Parent = context
	context.Parent = ReplicatedStorage
	return action
end

return JumpController
