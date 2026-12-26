--!strict
-- Moves Roblox's shift lock from Shift to Alt, because Shift sprints. It only works for players who
-- turned on "Shift Lock Switch" in their own Roblox settings; a game cannot turn that on.
local StarterPlayer = game:GetService("StarterPlayer")

local LOAD_SECONDS = 10
local PATH = { "PlayerModule", "InputContexts", "CameraContext", "MouseLockSwitchAction" }

local ShiftLockController = {}

local function setKey(action: Instance, bindingName: string, keyCode: Enum.KeyCode)
	local binding = action:WaitForChild(bindingName, LOAD_SECONDS)
	if binding and binding:IsA("InputBinding") then
		binding.KeyCode = keyCode
	else
		warn(`Shift lock: no {bindingName}, so its key did not change`)
	end
end

function ShiftLockController.init()
	task.spawn(function()
		local action: Instance = StarterPlayer
		for _, name in PATH do
			local child = action:WaitForChild(name, LOAD_SECONDS)
			if not child then
				warn(`Shift lock: no {name}, so its key did not change`)
				return
			end
			action = child
		end
		setKey(action, "KeyboardPrimaryBinding", Enum.KeyCode.LeftAlt)
		-- Not the right Alt: on many keyboards it is AltGr, for typing.
		setKey(action, "KeyboardSecondaryBinding", Enum.KeyCode.None)
	end)
end

return ShiftLockController
