--!strict
-- Red around the whole screen when a guard's bullet hits you: full at once, then it fades. A new hit
-- starts it again. Reads the player attribute "BulletHitAt".
local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local HitFlashConfig = require(ReplicatedStorage.Shared.Config.HitFlashConfig)
local Build = require(script.Parent.Build)
local Icons = require(script.Parent.Icons)
local Theme = require(script.Parent.Theme)

local FADE = TweenInfo.new(HitFlashConfig.FadeSeconds, Enum.EasingStyle.Linear)

local HitFlash = {}

function HitFlash.mount(gui: ScreenGui)
	local flash = Build.make("ImageLabel", {
		Name = "HitFlash",
		BackgroundTransparency = 1,
		Image = Icons.HitFlash,
		ImageColor3 = Theme.Danger,
		ImageTransparency = 1,
		Size = UDim2.fromScale(1, 1),
		Parent = gui,
	})
	local fade = TweenService:Create(flash, FADE, { ImageTransparency = 1 })

	Players.LocalPlayer:GetAttributeChangedSignal("BulletHitAt"):Connect(function()
		fade:Cancel()
		flash.ImageTransparency = 1 - HitFlashConfig.Strength
		fade:Play()
	end)

	-- Otherwise the first hit of a game would flash before the picture has arrived.
	task.spawn(function()
		ContentProvider:PreloadAsync({ flash })
	end)
end

return HitFlash
