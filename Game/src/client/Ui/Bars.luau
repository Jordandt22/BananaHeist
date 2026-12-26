--!strict
-- Bottom left: the bag filling up, and stamina while it drains or refills. On a touch screen it sits
-- just above the thumbstick.
local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")

local Build = require(script.Parent.Build)
local Icons = require(script.Parent.Icons)
local Layout = require(script.Parent.Layout)
local Theme = require(script.Parent.Theme)

local BOTTOM = 14
-- Clears Roblox's thumbstick, which is bigger on a tablet and does not grow with our scale.
local BOTTOM_TOUCH = 135
local BOTTOM_TABLET = 200
local TABLET_HEIGHT = 500

local Bars = {}

local function createRow(name: string, order: number, icon: Icons.Icon, blocks: Frame): Frame
	return Build.group({ Name = name, LayoutOrder = order }, {
		Build.list(Enum.FillDirection.Horizontal, 6),
		Build.icon(icon, 13, nil, { LayoutOrder = -1 }),
		blocks,
	})
end

-- Returns a function that shows how full the bag is, or nil when nobody is filling one.
function Bars.mount(gui: ScreenGui): (share: number?) -> ()
	local player = Players.LocalPlayer
	local bagMeter = Build.blocks(Theme.Accent)
	local staminaMeter, setStaminaColor = Build.blocks(Theme.Stamina)
	local bagRow = createRow("BagFill", 1, Icons.Bag, bagMeter.frame)
	local staminaRow = createRow("Stamina", 2, Icons.Bolt, staminaMeter.frame)
	bagRow.Visible = false

	local scale = Instance.new("UIScale")
	local panel = Build.panel(
		{
			Name = "Bars",
			AnchorPoint = Vector2.new(0, 1),
			Parent = gui,
		},
		10,
		{
			Build.padding(9, 7),
			Build.list(Enum.FillDirection.Vertical, 5),
			scale,
			bagRow,
			staminaRow,
		}
	)

	local function render()
		local stamina = player:GetAttribute("Stamina") or 1
		staminaMeter.set(stamina)
		-- Red after running empty, until you can sprint again.
		setStaminaColor(if player:GetAttribute("Winded") then Theme.Danger else Theme.Stamina)
		staminaRow.Visible = stamina < 1 and player:GetAttribute("Down") ~= true
		panel.Visible = bagRow.Visible or staminaRow.Visible
	end
	for _, name in { "Stamina", "Winded", "Down" } do
		player:GetAttributeChangedSignal(name):Connect(render)
	end
	render()

	local metrics: Layout.Metrics? = nil
	local function place()
		if metrics then
			local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
			local bottom = (if touch then BOTTOM_TOUCH else BOTTOM) * metrics.scale
			if touch and metrics.size.Y > TABLET_HEIGHT then
				bottom = math.max(bottom, BOTTOM_TABLET)
			end
			scale.Scale = metrics.scale
			panel.Position = UDim2.new(0, metrics.margin, 1, -bottom)
		end
	end
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(place)
	Layout.watch(function(newMetrics)
		metrics = newMetrics
		place()
	end)

	return function(share: number?)
		bagRow.Visible = share ~= nil
		bagMeter.set(share or 0)
		render()
	end
end

return Bars
