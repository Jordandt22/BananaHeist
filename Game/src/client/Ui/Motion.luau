--!strict
-- The UI's movements. A player who asked Roblox for less motion gets none.
local GuiService = game:GetService("GuiService")
local TweenService = game:GetService("TweenService")

local POP = TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
local POP_FROM = 0.8

local Motion = {}

function Motion.pop(scale: UIScale)
	if GuiService.ReducedMotionEnabled then
		scale.Scale = 1
		return
	end
	scale.Scale = POP_FROM
	TweenService:Create(scale, POP, { Scale = 1 }):Play()
end

return Motion
