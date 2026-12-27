--!strict
-- The view behind the menu and the room: the street with the van, seen from behind it.
local CollectionService = game:GetService("CollectionService")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local VAN_TAG = "VanModel"
-- From the van, whose nose points along its look direction: to the right, up and behind it.
local VIEW = CFrame.new(9, 6, 19) * CFrame.Angles(math.rad(-3), math.rad(8), 0)
local STEP_NAME = "LobbyCamera"

local LobbyCamera = {}

local isOn = false

-- Every frame, because a new monkey takes the camera back and the van can arrive late.
local function look()
	local camera = Workspace.CurrentCamera
	local van = CollectionService:GetTagged(VAN_TAG)[1]
	if camera and van and van:IsA("Model") then
		camera.CameraType = Enum.CameraType.Scriptable
		camera.CFrame = van:GetPivot() * VIEW
	end
end

function LobbyCamera.setOn(on: boolean)
	if on == isOn then
		return
	end
	isOn = on
	if on then
		RunService:BindToRenderStep(STEP_NAME, Enum.RenderPriority.Camera.Value + 1, look)
	else
		RunService:UnbindFromRenderStep(STEP_NAME)
		local camera = Workspace.CurrentCamera
		if camera then
			camera.CameraType = Enum.CameraType.Custom
		end
	end
end

return LobbyCamera
