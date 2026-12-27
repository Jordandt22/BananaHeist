--!strict
-- While you are down, the camera follows your head: the middle of a limp body can end up in the floor.
local Players = game:GetService("Players")
local Workspace = game:GetService("Workspace")

local DownCameraController = {}

function DownCameraController.init()
	local player = Players.LocalPlayer
	local wasDown = false

	local function update(character: Model?)
		local isDown = player:GetAttribute("Down") == true
		local camera = Workspace.CurrentCamera
		if not (character and camera and (isDown or wasDown)) then
			return
		end
		local subject = if isDown
			then character:WaitForChild("Head", 10)
			else character:FindFirstChildOfClass("Humanoid")
		if subject and character == player.Character then
			wasDown = isDown
			camera.CameraSubject = subject :: any
		end
	end
	player:GetAttributeChangedSignal("Down"):Connect(function()
		update(player.Character)
	end)
	player.CharacterAdded:Connect(update)
	update(player.Character)
end

return DownCameraController
