--!strict
-- The control hints on a computer, and the thumb buttons on a touch screen.
-- Each button presses its InputAction, and shows only while that action is Enabled.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Ammo = require(script.Parent.Ammo)
local Build = require(script.Parent.Build)
local Icons = require(script.Parent.Icons)
local Layout = require(script.Parent.Layout)
local Phase = require(script.Parent.Phase)
local Roll = require(script.Parent.Roll)
local Theme = require(script.Parent.Theme)

local HINTS = {
	{ key = "Shift", text = "Sprint" },
	{ key = "R", text = "Reload" },
	{ key = "Alt", text = "Shift lock" },
}
local DIMMED = 0.6 -- how see-through something is that does nothing now
local DIMMED_CAP = 0.93

type Spec = {
	size: number,
	spot: Vector2, -- from the top left corner of the aim button, in the mockup
	icon: Icons.Icon,
	iconSize: number,
}
local AIM: Spec = { size = 72, spot = Vector2.zero, icon = Icons.Aim, iconSize = 38 }
local SHOOT: Spec = { size = 64, spot = Vector2.new(7, -74), icon = Icons.Gun, iconSize = 40 }
local RELOAD: Spec = { size = 52, spot = Vector2.new(21, -134), icon = Icons.Reload, iconSize = 32 }
local SHOOT_RING = 76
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
	reload: InputAction?,
	peel: InputAction?, -- no thumb button, and neither has the bazooka: the toolbar slot is the button
	bazooka: InputAction?,
	ready: InputAction?, -- before the heist (Lobby)
}
type Button = {
	frame: TextButton,
	edge: UIStroke,
	scale: UIScale,
	icon: ImageLabel,
	action: InputAction,
	spec: Spec,
}

local Controls = {
	LeftmostSpot = SPRINT.spot.X, -- where the thumb buttons start, from the aim button
}

-- Returns a function that changes the words, and dims it all while the key does nothing.
local function createHint(
	order: number,
	key: string,
	text: string
): (Frame, (text: string, dimmed: boolean) -> ())
	local keyText = Build.text({ FontFace = Theme.ExtraBold, Text = key, TextSize = 12 })
	local words =
		Build.text({ LayoutOrder = 1, Text = text, TextColor3 = Theme.TextDim, TextSize = 12 })
	local cap = Build.group({
		Name = "Key",
		BackgroundColor3 = Theme.Empty,
		BackgroundTransparency = Theme.EmptyTransparency,
	}, {
		Build.corner(4),
		Build.padding(5, 1),
		Build.make("UISizeConstraint", { MinSize = Vector2.new(35, 0) }),
		Build.make("UIListLayout", { HorizontalAlignment = Enum.HorizontalAlignment.Center }),
		keyText,
	})
	local hint = Build.group(
		{ Name = text, LayoutOrder = order },
		{ Build.list(Enum.FillDirection.Horizontal, 7), cap, words }
	)
	return hint,
		function(newText, dimmed)
			words.Text = newText
			words.TextTransparency = if dimmed then DIMMED else 0
			keyText.TextTransparency = if dimmed then DIMMED else 0
			cap.BackgroundTransparency = if dimmed then DIMMED_CAP else Theme.EmptyTransparency
		end
end

local function createButton(gui: ScreenGui, action: InputAction, spec: Spec): Button
	local edge = Build.edge()
	edge.Thickness = 1.5
	local scale = Instance.new("UIScale")
	local icon = Build.icon(spec.icon, spec.iconSize, nil, {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
	})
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
		icon,
	})
	local binding = Instance.new("InputBinding")
	binding.Name = "TouchBinding"
	binding.UIButton = frame
	binding.Parent = action
	return {
		frame = frame,
		edge = edge,
		scale = scale,
		icon = icon,
		action = action,
		spec = spec,
	}
end

-- The shots on the corner of the shoot button, and the ring around it that fills during a reload.
local function addShots(button: Button)
	local number =
		Build.text({ FontFace = Theme.ExtraBold, TextColor3 = Theme.Panel, TextSize = 12 })
	local badge = Build.group({
		Name = "Shots",
		AnchorPoint = Vector2.new(0.5, 0.5),
		BackgroundTransparency = 0,
		Position = UDim2.fromScale(0.86, 0.08),
		ZIndex = 2, -- above the ring
		Parent = button.frame,
	}, { Build.circle(), Build.padding(8, 1), number })
	local ring = Build.ring(SHOOT_RING, 4, true)
	ring.frame.Name = "ReloadRing"
	ring.frame.AnchorPoint = Vector2.new(0.5, 0.5)
	ring.frame.Position = UDim2.fromScale(0.5, 0.5)
	ring.frame.Parent = button.frame

	local filling: RBXScriptConnection? = nil
	Ammo.watch(function(shots)
		local rockets = shots.rockets or 0
		local low = if shots.bazooka then rockets == 0 else shots.low
		local waiting = shots.reloading and not shots.bazooka
		Icons.apply(button.icon, if shots.bazooka then Icons.Bazooka else Icons.Gun)
		number.Text = if shots.bazooka then tostring(rockets) else `{shots.loaded} / {shots.spare}`
		badge.BackgroundColor3 = if low then Theme.Danger else Theme.Accent
		ring.frame.Visible = waiting
		button.icon.ImageTransparency = if waiting then DIMMED / 2 else 0
		if waiting and not filling then
			filling = RunService.RenderStepped:Connect(function()
				ring.set(Ammo.getReload() or 0)
			end)
		elseif filling and not waiting then
			filling:Disconnect()
			filling = nil
		end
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
	local crouchHint, setCrouchHint = createHint(0, "C", "Crouch")
	crouchHint.Parent = hints
	for order, hint in HINTS do
		local line, setLine = createHint(order, hint.key, hint.text)
		line.Parent = hints
		if hint.text == "Reload" then
			local function dim()
				setLine(hint.text, Ammo.isBazooka()) -- the bazooka has nothing to reload
			end
			player:GetAttributeChangedSignal("InHand"):Connect(dim)
			dim()
		end
	end

	local sprint = createButton(gui, actions.sprint, SPRINT)
	local crouch = createButton(gui, actions.crouch, CROUCH)
	local buttons = { sprint, crouch }
	if actions.jump then
		table.insert(buttons, createButton(gui, actions.jump, JUMP))
	end
	if actions.shoot then
		local shoot = createButton(gui, actions.shoot, SHOOT)
		addShots(shoot)
		table.insert(buttons, shoot)
	end
	if actions.reload then
		table.insert(buttons, createButton(gui, actions.reload, RELOAD))
	end
	if actions.aim then
		local aim = createButton(gui, actions.aim, AIM)
		aim.edge.Thickness = 2
		setLit(aim.edge, true)
		table.insert(buttons, aim)
	end

	-- Not before the heist: you cannot shoot yet.
	local function isGunButton(button: Button): boolean
		return button.action == actions.aim
			or button.action == actions.shoot
			or button.action == actions.reload
	end
	-- The key reloads at any time, but the button is only there with the gun out.
	local function isOn(button: Button): boolean
		if button.action == actions.reload then
			return actions.shoot ~= nil and actions.shoot.Enabled and not Ammo.isBazooka()
		end
		return button.action.Enabled
	end
	local function render()
		local input = UserInputService.PreferredInput
		local active = player:GetAttribute("Down") ~= true and Phase.isActive()
		hints.Visible = active and input == Enum.PreferredInput.KeyboardAndMouse
		for _, button in buttons do
			button.frame.Visible = active
				and input == Enum.PreferredInput.Touch
				and isOn(button)
				and (Phase.isPlaying() or not isGunButton(button))
		end
	end
	for _, button in buttons do
		button.action:GetPropertyChangedSignal("Enabled"):Connect(render)
	end
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(render)
	Workspace:GetAttributeChangedSignal("HeistState"):Connect(render)
	for _, name in { "Down", "InHand" } do
		player:GetAttributeChangedSignal(name):Connect(render)
	end
	render()

	player:GetAttributeChangedSignal("Crouching"):Connect(function()
		setLit(crouch.edge, player:GetAttribute("Crouching") == true)
	end)
	player:GetAttributeChangedSignal("Sprinting"):Connect(function()
		setLit(sprint.edge, player:GetAttribute("Sprinting") == true)
	end)

	Roll.watch(function(sprinting, enough)
		local dimmed = sprinting and not enough
		setCrouchHint(if sprinting then "Roll" else "Crouch", dimmed)
		Icons.apply(crouch.icon, if sprinting then Icons.Roll else Icons.Crouch)
		crouch.icon.ImageTransparency = if dimmed then DIMMED else 0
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
