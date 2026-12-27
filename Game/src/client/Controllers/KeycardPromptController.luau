--!strict
-- Shows the keycard buttons only when they would work: "Steal" from behind the manager, "Use
-- keycard" to whoever holds it. The server checks again.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Detection = require(ReplicatedStorage.Shared.Detection)
local KeycardConfig = require(ReplicatedStorage.Shared.Config.KeycardConfig)

local CHECK_SECONDS = 0.1

local KeycardPromptController = {}

local function setPrompt(parent: Instance, name: string, enabled: boolean)
	local prompt = parent:FindFirstChild(name, true)
	if prompt and prompt:IsA("ProximityPrompt") then
		prompt.Enabled = enabled
	end
end

local function isBehind(manager: Instance, player: Player): boolean
	local managerRoot = manager:FindFirstChild("HumanoidRootPart")
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	return managerRoot ~= nil
		and managerRoot:IsA("BasePart")
		and root ~= nil
		and root:IsA("BasePart")
		and Detection.isBehind(
			managerRoot.CFrame,
			root.Position,
			KeycardConfig.BehindHalfAngleDegrees
		)
end

function KeycardPromptController.init()
	local player = Players.LocalPlayer
	task.spawn(function()
		while true do
			for _, manager in CollectionService:GetTagged("Manager") do
				setPrompt(manager, "StealKeycard", isBehind(manager, player))
			end
			for _, reader in CollectionService:GetTagged("KeycardReader") do
				local canUse = player:GetAttribute("HasKeycard") == true
					and Workspace:GetAttribute("VaultOpen") ~= true -- it may have been drilled open
					and player:GetAttribute("Drilling") ~= true -- the same key cools the drill
				setPrompt(reader, "UseKeycard", canUse)
			end
			task.wait(CHECK_SECONDS)
		end
	end)
end

return KeycardPromptController
