--!strict
-- What you carry, bottom centre. One slot for now, the banana gun; the peel comes later. The slot
-- presses the same action as the key: it takes the gun out or puts it away.
local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Build = require(script.Parent.Build)
local Icons = require(script.Parent.Icons)
local Layout = require(script.Parent.Layout)
local Theme = require(script.Parent.Theme)

local SLOT_SIZE = 48
local ICON_SIZE = 34
local BOTTOM = 14
local BOTTOM_TOUCH = 10

local Toolbar = {}

-- `shoot` is Enabled only while the gun is out.
function Toolbar.mount(gui: ScreenGui, aim: InputAction, shoot: InputAction)
	local player = Players.LocalPlayer
	local edge = Build.edge()
	local scale = Instance.new("UIScale")
	local number = Build.text({
		Name = "Number",
		FontFace = Theme.ExtraBold,
		Position = UDim2.fromOffset(5, 3),
		Text = "1",
		TextColor3 = Theme.TextDim,
		TextSize = 12,
		ZIndex = 2,
	})
	local slot = Build.make("TextButton", {
		Name = "GunSlot",
		AnchorPoint = Vector2.new(0.5, 1),
		AutoButtonColor = false,
		BackgroundColor3 = Theme.Slot,
		BackgroundTransparency = Theme.SlotTransparency,
		Size = UDim2.fromOffset(SLOT_SIZE, SLOT_SIZE),
		Text = "",
		Parent = gui,
	}, {
		Build.corner(8),
		edge,
		scale,
		number,
		Build.icon(Icons.Gun, ICON_SIZE, nil, {
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.54),
		}),
	})
	local binding = Instance.new("InputBinding")
	binding.Name = "SlotBinding"
	binding.UIButton = slot
	binding.Parent = aim

	local function render()
		slot.Visible = player:GetAttribute("Down") ~= true
			and Workspace:GetAttribute("HeistState") == "Playing"
		number.Visible = UserInputService.PreferredInput == Enum.PreferredInput.KeyboardAndMouse
		local out = shoot.Enabled
		edge.Color = if out then Theme.Accent else Theme.Line
		edge.Transparency = if out then 0 else Theme.LineTransparency
		edge.Thickness = if out then 2 else 1
	end
	shoot:GetPropertyChangedSignal("Enabled"):Connect(render)
	Workspace:GetAttributeChangedSignal("HeistState"):Connect(render)
	player:GetAttributeChangedSignal("Down"):Connect(render)
	render()

	local metrics: Layout.Metrics? = nil
	local function place()
		if metrics then
			local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
			local bottom = if touch then BOTTOM_TOUCH else BOTTOM
			scale.Scale = metrics.scale
			slot.Position = UDim2.new(0.5, 0, 1, -bottom * metrics.scale)
		end
	end
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(function()
		render()
		place()
	end)
	Layout.watch(function(newMetrics)
		metrics = newMetrics
		place()
	end)
end

return Toolbar
