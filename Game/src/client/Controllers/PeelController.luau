--!strict
-- Drops a banana peel behind you: by key, controller or an on-screen button bound to the action. Also
-- plays the sounds of a peel that lands and a guard who slips. The sounds are stand-ins.
local CollectionService = game:GetService("CollectionService")
local Debris = game:GetService("Debris")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local KEYS = { Enum.KeyCode.Two, Enum.KeyCode.ButtonR1 }
local PEEL_TAG = "BananaPeel"
local GUARD_TAG = "Guard"
local DROP_SOUND = "rbxasset://sounds/splat.wav"
local SLIP_SOUND = "rbxasset://sounds/swoosh.wav"
local SOUND_SECONDS = 3

local PeelController = {}

local function playSound(parent: Instance?, id: string)
	if not parent then
		return
	end
	local sound = Instance.new("Sound")
	sound.SoundId = id
	sound.Volume = 0.6
	sound.RollOffMaxDistance = 80
	sound.Parent = parent
	sound:Play()
	Debris:AddItem(sound, SOUND_SECONDS)
end

local function onPeel(peel: Instance)
	if peel:IsA("Model") then
		playSound(peel.PrimaryPart, DROP_SOUND)
	end
end

local function onGuard(guard: Instance)
	guard:GetAttributeChangedSignal("Slipped"):Connect(function()
		if guard:GetAttribute("Slipped") then
			playSound(guard:FindFirstChild("Head"), SLIP_SOUND)
		end
	end)
end

function PeelController.init(): InputAction
	local remote = ReplicatedStorage:WaitForChild("DropPeel") :: RemoteEvent
	local context = Instance.new("InputContext")
	context.Name = "PeelContext"
	local action = Instance.new("InputAction")
	action.Name = "Peel"
	for _, keyCode in KEYS do
		local binding = Instance.new("InputBinding")
		binding.KeyCode = keyCode
		binding.Parent = action
	end
	action.Pressed:Connect(function()
		remote:FireServer()
	end)
	action.Parent = context
	context.Parent = ReplicatedStorage

	CollectionService:GetInstanceAddedSignal(PEEL_TAG):Connect(onPeel)
	CollectionService:GetInstanceAddedSignal(GUARD_TAG):Connect(onGuard)
	for _, guard in CollectionService:GetTagged(GUARD_TAG) do
		onGuard(guard)
	end
	return action
end

return PeelController
