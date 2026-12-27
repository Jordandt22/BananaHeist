--!strict
-- Saying you are ready for the heist, by key, controller or on-screen button; pressing again takes it
-- back. The screen for it is in client/Ui.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local KEYS = { Enum.KeyCode.E, Enum.KeyCode.ButtonX } -- the action key; prompts are off meanwhile

local ReadyController = {}

local player = Players.LocalPlayer

-- The action is only on while the crew gathers.
function ReadyController.init(): InputAction
	local remote = ReplicatedStorage:WaitForChild("SetReady") :: RemoteEvent
	local context = Instance.new("InputContext")
	context.Name = "ReadyContext"
	local action = Instance.new("InputAction")
	action.Name = "Ready"
	for _, keyCode in KEYS do
		local binding = Instance.new("InputBinding")
		binding.KeyCode = keyCode
		binding.Parent = action
	end
	action.Pressed:Connect(function()
		remote:FireServer(player:GetAttribute("Ready") ~= true)
	end)
	local function update()
		action.Enabled = Workspace:GetAttribute("HeistState") == "Gathering"
	end
	Workspace:GetAttributeChangedSignal("HeistState"):Connect(update)
	update()
	action.Parent = context
	context.Parent = ReplicatedStorage
	return action
end

return ReadyController
