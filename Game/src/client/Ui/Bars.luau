--!strict
-- Bottom left: your health and stamina, always, with the bag above them while you fill one.
-- On a touch screen it sits just above the thumbstick.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local HealthConfig = require(ReplicatedStorage.Shared.Config.HealthConfig)
local MovementConfig = require(ReplicatedStorage.Shared.Config.MovementConfig)
local Build = require(script.Parent.Build)
local Icons = require(script.Parent.Icons)
local Layout = require(script.Parent.Layout)
local Motion = require(script.Parent.Motion)
local Phase = require(script.Parent.Phase)
local Theme = require(script.Parent.Theme)

local LOW_SHARE = 0.2 -- of your health; two blocks
local ICON_SIZE = 13
local ROW_GAP = 5
local BOTTOM = 14
-- Clears a crew list of four above, and Roblox's thumbstick below, which is bigger on a tablet
-- and does not grow with our scale.
local BOTTOM_TOUCH = 124
local BOTTOM_TABLET = 200
local TABLET_HEIGHT = 500

local Bars = {}

local function createRow(name: string, order: number, icon: GuiObject, blocks: Frame): Frame
	icon.LayoutOrder = -1
	return Build.group({ Name = name, LayoutOrder = order }, {
		Build.list(Enum.FillDirection.Horizontal, 6),
		icon,
		blocks,
	})
end

-- Low health shows on the heart and on the edge of the panel, because the blocks are red already.
local function mountHealth(player: Player, edge: UIStroke): Frame
	local beat = Instance.new("UIScale")
	local heart = Build.icon(Icons.Heart, ICON_SIZE, nil, {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
	})
	beat.Parent = heart
	-- A slot of a fixed size, so the panel does not beat along with the heart.
	local slot = Build.make("Frame", {
		Name = "Heart",
		BackgroundTransparency = 1,
		Size = UDim2.fromOffset(ICON_SIZE, ICON_SIZE),
	}, { heart })
	local meter = Build.blocks(Theme.Health)
	local row = createRow("Health", 2, slot, meter.frame)
	local down = Build.text({
		Name = "Down",
		FontFace = Theme.ExtraBold,
		LayoutOrder = 2,
		Text = "DOWN",
		TextColor3 = Theme.Danger,
		TextSize = 12,
		Parent = row,
	})

	local stopBeating: (() -> ())? = nil
	local function render()
		local isDown = player:GetAttribute("Down") == true
		local health = player:GetAttribute("Health") or HealthConfig.PlayerHealth
		local share = if isDown then 0 else health / HealthConfig.PlayerHealth
		local low = share <= LOW_SHARE
		meter.set(share)
		down.Visible = isDown
		heart.ImageColor3 = if low then Theme.Danger else Theme.Text

		local warn = low and not isDown
		Build.light(edge, if warn then Theme.Danger else nil)
		if warn and not stopBeating then
			stopBeating = Motion.beat(beat)
		elseif stopBeating and not warn then
			stopBeating()
			stopBeating = nil
		end
	end
	player:GetAttributeChangedSignal("Health"):Connect(render)
	player:GetAttributeChangedSignal("Down"):Connect(render)
	render()
	return row
end

-- Pale and blinking after running empty, until you can sprint again. What a roll costs goes at once and
-- shows as outlines for a moment.
local function mountStamina(player: Player): Frame
	local meter, setColor, showSpent = Build.blocks(Theme.Stamina)
	local bolt = Build.icon(Icons.Bolt, ICON_SIZE)
	local row = createRow("Stamina", 3, bolt, meter.frame)
	local stopBlinking: (() -> ())? = nil
	local before = 1
	local function render()
		local share = player:GetAttribute("Stamina") or 1
		meter.set(share)
		-- Sprinting drains it in much smaller steps.
		if before - share > MovementConfig.RollStaminaShare / 2 then
			showSpent(before)
		end
		before = share
		local winded = player:GetAttribute("Winded") == true
		if winded and not stopBlinking then
			stopBlinking = Motion.blink(function(on)
				setColor(if on then Theme.StaminaEmpty else Theme.Stamina)
				bolt.ImageColor3 = if on then Theme.StaminaEmpty else Theme.Text
			end)
		elseif stopBlinking and not winded then
			stopBlinking()
			stopBlinking = nil
			setColor(Theme.Stamina)
			bolt.ImageColor3 = Theme.Text
		end
	end
	for _, name in { "Stamina", "Winded" } do
		player:GetAttributeChangedSignal(name):Connect(render)
	end
	render()
	return row
end

-- Returns a function that shows how full the bag is, or nil when nobody is filling one.
function Bars.mount(gui: ScreenGui): (share: number?) -> ()
	local player = Players.LocalPlayer
	local edge = Build.edge()
	local bagMeter = Build.blocks(Theme.Accent)
	local bagRow = createRow("BagFill", 1, Build.icon(Icons.Bag, ICON_SIZE), bagMeter.frame)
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
			Build.list(Enum.FillDirection.Vertical, ROW_GAP),
			scale,
			bagRow,
			mountHealth(player, edge),
			mountStamina(player),
		},
		edge
	)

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

	local function render()
		panel.Visible = Phase.isActive()
	end
	Workspace:GetAttributeChangedSignal("HeistState"):Connect(render)
	render()

	return function(share: number?)
		bagRow.Visible = share ~= nil
		bagMeter.set(share or 0)
	end
end

return Bars
