--!strict
-- The control hints on a computer, and the thumb buttons on a touch screen.
-- Each button presses its InputAction, and shows only while that action is Enabled.
local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Ammo = require(script.Parent.Ammo)
local Build = require(script.Parent.Build)
local Icons = require(script.Parent.Icons)
local Layout = require(script.Parent.Layout)
local Phase = require(script.Parent.Phase)
local Theme = require(script.Parent.Theme)

local HINTS = {
	{ key = "C", text = "Crouch" },
	{ key = "Shift", text = "Sprint" },
	{ key = "Alt", text = "Shift lock" },
}

type Spec = {
	size: number,
	spot: Vector2, -- from the top left corner of the aim button, in the mockup
	icon: Icons.Icon,
	iconSize: number,
}
local AIM: Spec = { size = 72, spot = Vector2.zero, icon = Icons.Aim, iconSize = 38 }
local SHOOT: Spec = { size = 64, spot = Vector2.new(7, -74), icon = Icons.Gun, iconSize = 40 }
local JUMP: Spec = { size = 60, spot = Vector2.new(-72, 12), icon = Icons.Jump, iconSize = 42 }
local CROUCH: Spec = { size = 52, spot = Vector2.new(-57, -54), icon = Icons.Crouch, iconSize = 36 }
local SPRINT: Spec =
	{ size = 52, spot = Vector2.new(-119, -30), icon = Icons.Sprint, iconSize = 36 }

-- Without jump, aim or shoot, that button is not drawn (and without jump, Roblox's own has to stay).
export type Actions = {
	sprint: InputAction,
	crouch: InputAction,
	jump: InputAction?,
	aim: InputAction?,
	shoot: InputAction?,
	peel: InputAction?, -- has no thumb button: its toolbar slot is the button
	ready: InputAction?, -- before the heist (Lobby)
}
type Button = { frame: TextButton, edge: UIStroke, scale: UIScale, action: InputAction, spec: Spec }

local Controls = {
	LeftmostSpot = SPRINT.spot.X, -- where the thumb buttons start, from the aim button
}

local function createHint(order: number, key: string, text: string): Frame
	local cap = Build.group({
		Name = "Key",
		BackgroundColor3 = Theme.Empty,
		BackgroundTransparency = Theme.EmptyTransparency,
	}, {
		Build.corner(4),
		Build.padding(5, 1),
		Build.make("UISizeConstraint", { MinSize = Vector2.new(35, 0) }),
		Build.make("UIListLayout", { HorizontalAlignment = Enum.HorizontalAlignment.Center }),
		Build.text({ FontFace = Theme.ExtraBold, Text = key, TextSize = 12 }),
	})
	return Build.group({ Name = text, LayoutOrder = order }, {
		Build.list(Enum.FillDirection.Horizontal, 7),
		cap,
		Build.text({ LayoutOrder = 1, Text = text, TextColor3 = Theme.TextDim, TextSize = 12 }),
	})
end

local function createButton(gui: ScreenGui, action: InputAction, spec: Spec): Button
	local edge = Build.edge()
	edge.Thickness = 1.5
	local scale = Instance.new("UIScale")
	local frame = Build.make("TextButton", {
		Name = action.Name,
		AutoButtonColor = false,
		BackgroundColor3 = Theme.Panel,
		BackgroundTransparency = Theme.PanelTransparency,
		Size = UDim2.fromOffset(spec.size, spec.size),
		Text = "",
		Parent = gui,
	}, {
		Build.circle(),
		edge,
		scale,
		Build.icon(spec.icon, spec.iconSize, nil, {
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5),
		}),
	})
	local binding = Instance.new("InputBinding")
	binding.Name = "TouchBinding"
	binding.UIButton = frame
	binding.Parent = action
	return { frame = frame, edge = edge, scale = scale, action = action, spec = spec }
end

-- The shots left, on the corner of the shoot button.
local function addAmmoBadge(button: Button)
	local number =
		Build.text({ FontFace = Theme.ExtraBold, TextColor3 = Theme.Panel, TextSize = 12 })
	local badge = Build.group({
		Name = "Shots",
		AnchorPoint = Vector2.new(0.5, 0.5),
		BackgroundTransparency = 0,
		Position = UDim2.fromScale(0.86, 0.08),
		Parent = button.frame,
	}, { Build.circle(), Build.padding(8, 1), number })
	Ammo.watch(function(left, low)
		number.Text = tostring(left)
		badge.BackgroundColor3 = if low then Theme.Danger else Theme.Accent
	end)
end

-- A yellow edge, like the selected item, while you crouch or sprint.
local function setLit(edge: UIStroke, lit: boolean)
	edge.Color = if lit then Theme.Accent else Theme.Line
	edge.Transparency = if lit then 0 else Theme.LineTransparency
end

function Controls.mount(gui: ScreenGui, actions: Actions)
	local player = Players.LocalPlayer
	local hintScale = Instance.new("UIScale")
	local hints = Build.panel({
		Name = "ControlHints",
		AnchorPoint = Vector2.new(1, 0.5),
		Parent = gui,
	}, 9, { Build.padding(9, 8), Build.list(Enum.FillDirection.Vertical, 5), hintScale })
	for order, hint in HINTS do
		createHint(order, hint.key, hint.text).Parent = hints
	end

	local sprint = createButton(gui, actions.sprint, SPRINT)
	local crouch = createButton(gui, actions.crouch, CROUCH)
	local buttons = { sprint, crouch }
	if actions.jump then
		table.insert(buttons, createButton(gui, actions.jump, JUMP))
	end
	if actions.shoot then
		local shoot = createButton(gui, actions.shoot, SHOOT)
		addAmmoBadge(shoot)
		table.insert(buttons, shoot)
	end
	if actions.aim then
		local aim = createButton(gui, actions.aim, AIM)
		aim.edge.Thickness = 2
		setLit(aim.edge, true)
		table.insert(buttons, aim)
	end

	-- Not before the heist: you cannot shoot yet.
	local function isGunButton(button: Button): boolean
		return button.action == actions.aim or button.action == actions.shoot
	end
	local function render()
		local input = UserInputService.PreferredInput
		local active = player:GetAttribute("Down") ~= true and Phase.isActive()
		hints.Visible = active and input == Enum.PreferredInput.KeyboardAndMouse
		for _, button in buttons do
			button.frame.Visible = active
				and input == Enum.PreferredInput.Touch
				and button.action.Enabled
				and (Phase.isPlaying() or not isGunButton(button))
		end
	end
	for _, button in buttons do
		button.action:GetPropertyChangedSignal("Enabled"):Connect(render)
	end
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(render)
	Workspace:GetAttributeChangedSignal("HeistState"):Connect(render)
	player:GetAttributeChangedSignal("Down"):Connect(render)
	render()

	player:GetAttributeChangedSignal("Crouching"):Connect(function()
		setLit(crouch.edge, player:GetAttribute("Crouching") == true)
	end)
	actions.sprint.Pressed:Connect(function()
		setLit(sprint.edge, true)
	end)
	actions.sprint.Released:Connect(function()
		setLit(sprint.edge, false)
	end)

	Layout.watch(function(metrics)
		hintScale.Scale = metrics.scale
		hints.Position = UDim2.new(1, -metrics.margin, 0.47, 0)
		for _, button in buttons do
			local spot = metrics.thumb + button.spec.spot * metrics.scale
			button.scale.Scale = metrics.scale
			button.frame.Position = UDim2.fromOffset(spot.X, spot.Y)
		end
	end)
end

return Controls
