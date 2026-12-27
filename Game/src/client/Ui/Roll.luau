--!strict
-- Whether the crouch button rolls right now: while you sprint and move. MovementController decides it
-- and tells it with the player attribute "Sprinting"; this only follows.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local MovementConfig = require(ReplicatedStorage.Shared.Config.MovementConfig)

local Roll = {}

-- Calls back when it changes. `enough` is whether there is stamina for a roll.
function Roll.watch(render: (rolls: boolean, enough: boolean) -> ())
	local player = Players.LocalPlayer
	local wasRolling, wasEnough = false, true
	local checking: RBXScriptConnection? = nil

	local function update()
		local character = player.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		local rolls = player:GetAttribute("Sprinting") == true
			and humanoid ~= nil
			and humanoid.MoveDirection.Magnitude > 1e-3
		-- The server sends the bar in steps, so exactly the cost may be a little less.
		local enough = (player:GetAttribute("Stamina") or 1) > MovementConfig.RollStaminaShare
		if rolls ~= wasRolling or enough ~= wasEnough then
			wasRolling, wasEnough = rolls, enough
			render(rolls, enough)
		end
	end

	-- Moving has no signal, so look every frame, but only during a sprint.
	local function onSprinting()
		local sprinting = player:GetAttribute("Sprinting") == true
		if sprinting and not checking then
			checking = RunService.RenderStepped:Connect(update)
		elseif checking and not sprinting then
			checking:Disconnect()
			checking = nil
		end
		update()
	end
	player:GetAttributeChangedSignal("Sprinting"):Connect(onSprinting)
	onSprinting()
end

return Roll
