--!strict
-- What you carry, bottom centre: the banana gun, the banana peel, and the bazooka if you own it. A slot
-- presses the same action as its key: the weapon comes out or goes away, a peel is dropped. How many
-- are left is on the slot. While a weapon is out, its shots are also bigger next to the slots, with the
-- gun's spare ones (on a touch screen: on the shoot button, Controls).
local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Ammo = require(script.Parent.Ammo)
local Build = require(script.Parent.Build)
local Icons = require(script.Parent.Icons)
local Layout = require(script.Parent.Layout)
local Phase = require(script.Parent.Phase)
local Theme = require(script.Parent.Theme)

local SLOT_SIZE = 48
local SLOT_GAP = 6
local ICON_SIZE = 34
local BOTTOM = 14
local BOTTOM_TOUCH = 10
local AMMO_GAP = 9
local DIMMED = 0.6 -- how see-through a picture is when none are left

type Slot = {
	frame: TextButton,
	edge: UIStroke,
	scale: UIScale,
	key: TextLabel,
	left: TextLabel,
	icon: ImageLabel,
}

local Toolbar = {}

-- From the bottom of the screen to the top of the slots, before scaling.
function Toolbar.getTop(touch: boolean): number
	return SLOT_SIZE + (if touch then BOTTOM_TOUCH else BOTTOM)
end

local function createSlot(
	gui: ScreenGui,
	name: string,
	key: string,
	source: Icons.Icon,
	action: InputAction
): Slot
	local edge = Build.edge()
	local scale = Instance.new("UIScale")
	local keyLabel = Build.text({
		Name = "Number",
		FontFace = Theme.ExtraBold,
		Position = UDim2.fromOffset(5, 3),
		Text = key,
		TextColor3 = Theme.TextDim,
		TextSize = 12,
		ZIndex = 2,
	})
	local left = Build.text({
		Name = "Left",
		AnchorPoint = Vector2.new(1, 1),
		FontFace = Theme.ExtraBold,
		Position = UDim2.new(1, -5, 1, -2),
		Text = "",
		TextSize = 12,
		ZIndex = 2,
	})
	local icon = Build.icon(source, ICON_SIZE, nil, {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.54),
	})
	local frame = Build.make("TextButton", {
		Name = name,
		AnchorPoint = Vector2.new(0.5, 1),
		AutoButtonColor = false,
		BackgroundColor3 = Theme.Slot,
		BackgroundTransparency = Theme.SlotTransparency,
		Size = UDim2.fromOffset(SLOT_SIZE, SLOT_SIZE),
		Text = "",
		Parent = gui,
	}, { Build.corner(8), edge, scale, keyLabel, left, icon })
	local binding = Instance.new("InputBinding")
	binding.Name = "SlotBinding"
	binding.UIButton = frame
	binding.Parent = action
	return { frame = frame, edge = edge, scale = scale, key = keyLabel, left = left, icon = icon }
end

local function watchPeels(player: Player, slot: Slot)
	local function render()
		local left = player:GetAttribute("Peels")
		local none = left == 0
		slot.left.Text = if type(left) == "number" then tostring(left) else ""
		slot.left.TextColor3 = if none then Theme.Danger else Theme.Text
		slot.icon.ImageTransparency = if none then DIMMED else 0
	end
	player:GetAttributeChangedSignal("Peels"):Connect(render)
	render()
end

-- `shoot` is Enabled only while a weapon is out.
function Toolbar.mount(
	gui: ScreenGui,
	aim: InputAction,
	shoot: InputAction,
	peel: InputAction?,
	bazooka: InputAction?
)
	local player = Players.LocalPlayer
	local gun = createSlot(gui, "GunSlot", "1", Icons.Gun, aim)
	local slots = { gun }
	if peel then
		local slot = createSlot(gui, "PeelSlot", "2", Icons.Peel, peel)
		watchPeels(player, slot)
		table.insert(slots, slot)
	end
	local bazookaSlot: Slot? = nil
	if bazooka then
		bazookaSlot = createSlot(gui, "BazookaSlot", "3", Icons.Bazooka, bazooka)
	end

	local bigShots = Build.text({
		Name = "Shots",
		FontFace = Theme.ExtraBold,
		LayoutOrder = 1,
		TextSize = 17,
	})
	local spareShots = Build.text({
		Name = "Spare",
		FontFace = Theme.ExtraBold,
		LayoutOrder = 2,
		TextColor3 = Theme.TextDim,
		TextSize = 12,
	})
	local reloading = Build.text({
		Name = "Reloading",
		FontFace = Theme.ExtraBold,
		LayoutOrder = 1,
		Text = "Reloading",
		TextSize = 12,
	})
	local ammoIcon = Build.icon(Icons.Ammo, 18)
	local ammoScale = Instance.new("UIScale")
	local ammo = Build.panel(
		{
			Name = "Ammo",
			AnchorPoint = Vector2.new(0, 0.5),
			Parent = gui,
		},
		9,
		{
			Build.padding(9, 5),
			Build.list(Enum.FillDirection.Horizontal, 5),
			ammoScale,
			ammoIcon,
			bigShots,
			spareShots,
			reloading,
		}
	)
	Ammo.watch(function(shots)
		local rockets = shots.rockets or 0
		gun.left.Text = tostring(shots.loaded)
		gun.left.TextColor3 = if shots.low then Theme.Danger else Theme.Text
		if bazookaSlot then
			bazookaSlot.left.Text = tostring(rockets)
			bazookaSlot.icon.ImageTransparency = if rockets == 0 then DIMMED else 0
		end

		local low = if shots.bazooka then rockets == 0 else shots.low
		local waiting = shots.reloading and not shots.bazooka
		Icons.apply(ammoIcon, if shots.bazooka then Icons.BazookaSmall else Icons.Ammo)
		bigShots.Text = tostring(if shots.bazooka then rockets else shots.loaded)
		bigShots.TextColor3 = if low then Theme.Danger else Theme.Text
		bigShots.Visible = not waiting
		spareShots.Text = `/ {shots.spare}`
		spareShots.Visible = not waiting and not shots.bazooka
		reloading.Visible = waiting
	end)

	local function render()
		local shown = player:GetAttribute("Down") ~= true and Phase.isActive()
		local input, out = UserInputService.PreferredInput, shoot.Enabled
		for _, slot in slots do
			slot.frame.Visible = shown
			slot.key.Visible = input == Enum.PreferredInput.KeyboardAndMouse
		end
		ammo.Visible = shown and out and input ~= Enum.PreferredInput.Touch
		local holdsBazooka = Ammo.isBazooka()
		Build.light(gun.edge, if out and not holdsBazooka then Theme.Accent else nil)
		if bazookaSlot then
			Build.light(bazookaSlot.edge, if out and holdsBazooka then Theme.Accent else nil)
		end
	end
	player:GetAttributeChangedSignal("InHand"):Connect(render)
	shoot:GetPropertyChangedSignal("Enabled"):Connect(render)
	Workspace:GetAttributeChangedSignal("HeistState"):Connect(render)
	player:GetAttributeChangedSignal("Down"):Connect(render)
	render()

	local metrics: Layout.Metrics? = nil
	local function place()
		if metrics then
			local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
			local bottom = if touch then BOTTOM_TOUCH else BOTTOM
			local width = #slots * SLOT_SIZE + (#slots - 1) * SLOT_GAP
			for index, slot in slots do
				local x = (SLOT_SIZE - width) / 2 + (index - 1) * (SLOT_SIZE + SLOT_GAP)
				slot.scale.Scale = metrics.scale
				slot.frame.Position = UDim2.new(0.5, x * metrics.scale, 1, -bottom * metrics.scale)
			end
			ammoScale.Scale = metrics.scale
			local side = (width / 2 + AMMO_GAP) * metrics.scale
			ammo.Position = UDim2.new(0.5, side, 1, -(bottom + SLOT_SIZE / 2) * metrics.scale)
		end
	end
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(function()
		render()
		place()
	end)
	-- The third slot is there only for who owns a bazooka; the others move to stay in the middle.
	local function updateOwned()
		if bazookaSlot then
			local owned = player:GetAttribute("Rockets") ~= nil
			local index = table.find(slots, bazookaSlot)
			if owned and not index then
				table.insert(slots, bazookaSlot)
			elseif index and not owned then
				table.remove(slots, index)
				bazookaSlot.frame.Visible = false
			end
			render()
			place()
		end
	end
	if bazookaSlot then
		bazookaSlot.frame.Visible = false
	end
	player:GetAttributeChangedSignal("Rockets"):Connect(updateOwned)
	updateOwned()
	Layout.watch(function(newMetrics)
		metrics = newMetrics
		place()
	end)
end

return Toolbar
