--!strict
-- The scream of a customer who sees a gun. A stand-in sound until Sound Design has a real one. The "!"
-- over their head is in GuardIndicatorController.
local CollectionService = game:GetService("CollectionService")
local Debris = game:GetService("Debris")

local CIVILIAN_TAG = "Civilian"
local SOUND = "rbxasset://sounds/uuhhh.mp3"
local PITCH = 1.6
local HEARD_FROM = 150 -- studs

local ScreamController = {}

local function add(civilian: Instance)
	civilian:GetAttributeChangedSignal("Screaming"):Connect(function()
		local head = civilian:FindFirstChild("Head")
		if civilian:GetAttribute("Screaming") ~= true or not head then
			return
		end
		local sound = Instance.new("Sound")
		sound.Name = "Scream"
		sound.SoundId = SOUND
		sound.PlaybackSpeed = PITCH
		sound.RollOffMaxDistance = HEARD_FROM
		sound.Parent = head
		sound:Play()
		Debris:AddItem(sound, 3)
	end)
end

function ScreamController.init()
	CollectionService:GetInstanceAddedSignal(CIVILIAN_TAG):Connect(add)
	for _, civilian in CollectionService:GetTagged(CIVILIAN_TAG) do
		add(civilian)
	end
end

return ScreamController
