--!strict
-- The UI's movements. A player who asked Roblox for less motion gets none.
local GuiService = game:GetService("GuiService")
local TweenService = game:GetService("TweenService")

local POP = TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
local POP_FROM = 0.8
local BEAT = TweenInfo.new(0.35, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true)
local BEAT_TO = 1.25
local BLINK_SECONDS = 0.25 -- each colour, so two flashes a second

local Motion = {}

function Motion.pop(scale: UIScale)
	if GuiService.ReducedMotionEnabled then
		scale.Scale = 1
		return
	end
	scale.Scale = POP_FROM
	TweenService:Create(scale, POP, { Scale = 1 }):Play()
end

-- Beats like a heart until the function it returns is called.
function Motion.beat(scale: UIScale): () -> ()
	if GuiService.ReducedMotionEnabled then
		return function() end
	end
	local tween = TweenService:Create(scale, BEAT, { Scale = BEAT_TO })
	tween:Play()
	return function()
		tween:Cancel()
		scale.Scale = 1
	end
end

-- Calls back with true and false in turn until the function it returns is called.
function Motion.blink(show: (on: boolean) -> ()): () -> ()
	show(true)
	if GuiService.ReducedMotionEnabled then
		return function() end
	end
	local thread = task.spawn(function()
		local on = true
		while true do
			task.wait(BLINK_SECONDS)
			on = not on
			show(on)
		end
	end)
	return function()
		task.cancel(thread)
	end
end

return Motion
