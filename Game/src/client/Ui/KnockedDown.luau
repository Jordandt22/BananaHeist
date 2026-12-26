--!strict
-- What you see while you are down: a dark red view, "YOU'RE DOWN", and whether someone is helping.
-- Reads the player attributes "HelpedBy" (a UserId) and "HelpStartedAt" (server time).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local InjuryConfig = require(ReplicatedStorage.Shared.Config.InjuryConfig)
local Build = require(script.Parent.Build)
local Layout = require(script.Parent.Layout)
local Theme = require(script.Parent.Theme)

local WAITING = "A teammate can help you up"
local LOST = "Everyone is down. Heist lost"
local LEFT_BEHIND = "The crew left without you"

local KnockedDown = {}

function KnockedDown.mount(gui: ScreenGui, tintGui: ScreenGui)
	local player = Players.LocalPlayer
	local tint = Build.make("Frame", {
		Name = "DownTint",
		BackgroundColor3 = Theme.DownTint,
		BackgroundTransparency = Theme.DownTintTransparency,
		BorderSizePixel = 0,
		Size = UDim2.fromScale(1, 1),
		Parent = tintGui,
	})
	local title = Build.text({
		Name = "Title",
		FontFace = Theme.ExtraBold,
		Text = "YOU'RE DOWN",
		TextSize = 42,
	})
	Build.textShadow().Parent = title
	local rule = Build.make("Frame", {
		Name = "Rule",
		BackgroundColor3 = Theme.Danger,
		BorderSizePixel = 0,
		LayoutOrder = 1,
		Size = UDim2.fromOffset(56, 4),
	}, { Build.corner(2) })
	local dot = Build.dot(10, Theme.TextDim)
	local words = Build.text({ Name = "Words", LayoutOrder = 1, TextSize = 14 })
	local meter = Build.blocks(Theme.Accent)
	meter.frame.LayoutOrder = 2
	local helping = Build.panel({ Name = "Helping", LayoutOrder = 2 }, 10, {
		Build.padding(12, 9),
		Build.list(Enum.FillDirection.Horizontal, 9),
		dot,
		words,
		meter.frame,
	})
	local list = Build.list(Enum.FillDirection.Vertical, 10)
	list.HorizontalAlignment = Enum.HorizontalAlignment.Center
	local scale = Instance.new("UIScale")
	local block = Build.group({
		Name = "KnockedDown",
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.43),
		Parent = gui,
	}, { list, scale, title, rule, helping })

	local function render()
		local state = Workspace:GetAttribute("HeistState")
		local visible = player:GetAttribute("Down") == true and state ~= "Won"
		tint.Visible = visible
		block.Visible = visible

		local helperId = player:GetAttribute("HelpedBy")
		local helper = if type(helperId) == "number" and state == "Playing"
			then Players:GetPlayerByUserId(helperId)
			else nil
		dot.Visible = helper ~= nil
		meter.frame.Visible = helper ~= nil
		if helper then
			words.Text = `{helper.DisplayName} is helping you up`
			dot.BackgroundColor3 = helper:GetAttribute("BandanaColor") or Theme.TextDim
		else
			words.Text = if state == "Lost"
				then LOST
				elseif state == "Leaving" then LEFT_BEHIND
				else WAITING
		end
	end
	for _, name in { "Down", "HelpedBy" } do
		player:GetAttributeChangedSignal(name):Connect(render)
	end
	Workspace:GetAttributeChangedSignal("HeistState"):Connect(render)
	render()

	RunService.RenderStepped:Connect(function()
		if meter.frame.Visible then
			local startedAt = player:GetAttribute("HelpStartedAt")
			local held = if type(startedAt) == "number"
				then Workspace:GetServerTimeNow() - startedAt
				else 0
			meter.set(held / InjuryConfig.HelpUpSeconds)
		end
	end)

	Layout.watch(function(metrics)
		scale.Scale = metrics.scale
	end)
end

return KnockedDown
