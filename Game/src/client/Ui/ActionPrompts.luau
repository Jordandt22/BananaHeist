--!strict
-- What you can do here: a key and a label on a computer or controller, a round button near the right
-- thumb on a touch screen. Draws every ProximityPrompt whose Style is Custom.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local HealthConfig = require(ReplicatedStorage.Shared.Config.HealthConfig)
local Build = require(script.Parent.Build)
local HeistText = require(script.Parent.HeistText)
local Icons = require(script.Parent.Icons)
local Layout = require(script.Parent.Layout)
local Theme = require(script.Parent.Theme)

local PILE_TAG = "BananaPile"
-- Names of prompts.
local HELP_UP = "HelpUp" -- on a teammate who is down
local START_DRILL = "StartDrill"
local COOL_DRILL = "CoolDrill"
local DESKTOP_SPOT = Vector2.new(73, 52) -- from the middle of the screen
local DESKTOP_STEP = 54
-- From the top left corner of the aim button, in the mockup.
local TOUCH_SPOT = Vector2.new(-51, -128)
local TOUCH_STEP = 120 -- to the left: above it are the stars
local TOUCH_SIZE = 64

type Card = {
	prompt: ProximityPrompt,
	frame: GuiObject,
	scale: UIScale,
	ring: Build.Meter,
	touch: boolean,
	setHeld: ((held: boolean) -> ())?, -- when the words change while you hold
	heldSince: number?,
	connections: { RBXScriptConnection },
}

local ActionPrompts = {}

local cards: { Card } = {} -- in the order they appeared
local metrics: Layout.Metrics? = nil

-- On a touch screen: the picture and its colour, or nil when it has colours of its own.
local function getIcon(prompt: ProximityPrompt): (Icons.Icon, Color3?)
	if string.find(prompt.Name, "Keycard") then
		return Icons.Card, Theme.Accent
	elseif prompt.Name == HELP_UP then
		return Icons.HelpUp, Theme.Accent
	elseif prompt.Name == START_DRILL then
		return Icons.Drill, nil
	elseif prompt.Name == COOL_DRILL then
		return Icons.Cool, Theme.Text
	end
	return Icons.Bag, Theme.Accent
end

-- The bottom row of the drill panel shows these instead (DrillPanel), except on a touch screen.
local function isOnDrillPanel(card: Card): boolean
	return not card.touch
		and (
			card.prompt.Name == COOL_DRILL
			or card.prompt.Name == START_DRILL
				and Workspace:GetAttribute("DrillState") == "Overheated"
		)
end

-- Only for helping up: the name of who it is, and what they get.
local function getHeldText(prompt: ProximityPrompt): (string, string)
	return `Helping {prompt.ObjectText} up`, HeistText.getRevived(HealthConfig.ReviveShare)
end

-- The key, or a picture of the controller button.
local function createKey(
	prompt: ProximityPrompt,
	inputType: Enum.ProximityPromptInputType
): GuiObject
	if inputType == Enum.ProximityPromptInputType.Gamepad then
		return Build.make("ImageLabel", {
			Name = "Key",
			AnchorPoint = Vector2.new(0.5, 0.5),
			BackgroundTransparency = 1,
			Image = UserInputService:GetImageForKeyCode(prompt.GamepadKeyCode),
			Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.fromOffset(20, 20),
		})
	end
	return Build.text({
		Name = "Key",
		AnchorPoint = Vector2.new(0.5, 0.5),
		FontFace = Theme.ExtraBold,
		Position = UDim2.fromScale(0.5, 0.5),
		Text = Build.getKeyName(prompt.KeyboardKeyCode),
		TextSize = 14,
	})
end

local function createPanel(
	prompt: ProximityPrompt,
	inputType: Enum.ProximityPromptInputType,
	ring: Build.Meter
): (Frame, ((held: boolean) -> ())?)
	createKey(prompt, inputType).Parent = ring.frame
	local title =
		Build.text({ FontFace = Theme.ExtraBold, Text = prompt.ActionText, TextSize = 14 })
	local detail = Build.text({
		LayoutOrder = 1,
		Text = "Hold",
		TextColor3 = Theme.TextDim,
		TextSize = 12,
		Visible = prompt.HoldDuration > 0,
	})
	local words = Build.group({ Name = "Words", LayoutOrder = 1 }, {
		Build.list(Enum.FillDirection.Vertical, 0),
		title,
		detail,
	})
	local setHeld: ((held: boolean) -> ())? = nil
	if prompt.Name == HELP_UP then
		local heldTitle, heldDetail = getHeldText(prompt)
		setHeld = function(held)
			title.Text = if held then heldTitle else prompt.ActionText
			detail.Text = if held then heldDetail else "Hold"
		end
	end
	local panel = Build.panel({ Name = "Action" }, 10, {
		Build.padding(9, 6),
		Build.list(Enum.FillDirection.Horizontal, 9),
		ring.frame,
		words,
	})
	return panel, setHeld
end

local function createTouchButton(
	prompt: ProximityPrompt,
	ring: Build.Meter
): (TextButton, ((held: boolean) -> ())?)
	local freeText = HeistText.getTouchLabel(prompt.ActionText, prompt.HoldDuration)
	local urgent = prompt.Name == COOL_DRILL -- one tap, right now
	local words = Build.text({
		FontFace = Theme.ExtraBold,
		Text = freeText,
		TextColor3 = if urgent then Theme.Accent else Theme.Text,
		TextSize = 12,
	})
	local label = Build.panel(
		{
			Name = "Label",
			AnchorPoint = Vector2.new(0.5, 1),
			Position = UDim2.new(0.5, 0, 0, -7),
		},
		9,
		{
			Build.padding(9, 4),
			words,
		}
	)
	local icon, iconColor = getIcon(prompt)
	local button = Build.make("TextButton", {
		Name = "Action",
		AutoButtonColor = false,
		BackgroundColor3 = Theme.Panel,
		BackgroundTransparency = Theme.PanelTransparency,
		Size = UDim2.fromOffset(TOUCH_SIZE, TOUCH_SIZE),
		Text = "",
	}, {
		Build.circle(),
		ring.frame,
		Build.icon(icon, 32, iconColor, {
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5),
		}),
		label,
	})
	if urgent then
		ring.frame.Visible = false
		local edge = Build.edge()
		Build.light(edge, Theme.Accent)
		edge.Parent = button
	end

	local finger: InputObject? = nil
	button.InputBegan:Connect(function(input)
		local pressed = input.UserInputType == Enum.UserInputType.Touch
			or input.UserInputType == Enum.UserInputType.MouseButton1
		if pressed and not finger then
			finger = input
			prompt:InputHoldBegin()
			-- On the input itself, so sliding off the button does not leave it held.
			local connection: RBXScriptConnection
			connection = input:GetPropertyChangedSignal("UserInputState"):Connect(function()
				if input.UserInputState == Enum.UserInputState.End then
					connection:Disconnect()
					finger = nil
					prompt:InputHoldEnd()
				end
			end)
		end
	end)
	local setHeld: ((held: boolean) -> ())? = nil
	if prompt.Name == HELP_UP then
		local heldText = getHeldText(prompt)
		setHeld = function(held)
			words.Text = if held then heldText else freeText
		end
	end
	return button, setHeld
end

local function place()
	if not metrics then
		return
	end
	local before = 0
	for _, card in cards do
		card.frame.Visible = not isOnDrillPanel(card)
		if not card.frame.Visible then
			continue
		end
		card.scale.Scale = metrics.scale
		if card.touch then
			local spot = metrics.thumb + TOUCH_SPOT * metrics.scale
			card.frame.Position =
				UDim2.fromOffset(spot.X - before * TOUCH_STEP * metrics.scale, spot.Y)
		else
			local spot = (DESKTOP_SPOT + Vector2.yAxis * before * DESKTOP_STEP) * metrics.scale
			card.frame.Position = UDim2.new(0.5, spot.X, 0.5, spot.Y)
		end
		before += 1
	end
end

local function find(prompt: ProximityPrompt): (Card?, number?)
	for index, card in cards do
		if card.prompt == prompt then
			return card, index
		end
	end
	return nil, nil
end

local function hide(prompt: ProximityPrompt)
	local card, index = find(prompt)
	if card and index then
		table.remove(cards, index)
		for _, connection in card.connections do
			connection:Disconnect()
		end
		card.frame:Destroy()
		place()
	end
end

local function show(
	gui: ScreenGui,
	prompt: ProximityPrompt,
	inputType: Enum.ProximityPromptInputType
)
	hide(prompt)
	local touch = inputType == Enum.ProximityPromptInputType.Touch
	local ring = if touch then Build.ring(TOUCH_SIZE, 5) else Build.ring(35, 3.6)
	local frame: GuiObject, setHeld
	if touch then
		frame, setHeld = createTouchButton(prompt, ring)
	else
		frame, setHeld = createPanel(prompt, inputType, ring)
	end
	local scale = Instance.new("UIScale")
	scale.Parent = frame

	local card: Card = {
		prompt = prompt,
		frame = frame,
		scale = scale,
		ring = ring,
		touch = touch,
		setHeld = setHeld,
		heldSince = nil,
		connections = {},
	}
	table.insert(
		card.connections,
		prompt.PromptButtonHoldBegan:Connect(function()
			card.heldSince = os.clock()
			if setHeld then
				setHeld(true)
			end
		end)
	)
	table.insert(
		card.connections,
		prompt.PromptButtonHoldEnded:Connect(function()
			card.heldSince = nil
			if setHeld then
				setHeld(false)
			end
		end)
	)
	table.insert(cards, card)
	frame.Parent = gui
	place()
end

-- Nobody can act while down (themselves included) or once the heist is over.
local function updateEnabled()
	ProximityPromptService.Enabled = Players.LocalPlayer:GetAttribute("Down") ~= true
		and Workspace:GetAttribute("HeistState") == "Playing"
end

function ActionPrompts.mount(gui: ScreenGui, showBagFill: (share: number?) -> ())
	ProximityPromptService.PromptShown:Connect(function(prompt, inputType)
		if prompt.Style == Enum.ProximityPromptStyle.Custom then
			show(gui, prompt, inputType)
		end
	end)
	ProximityPromptService.PromptHidden:Connect(hide)

	local filling = false
	RunService.RenderStepped:Connect(function()
		local bagShare: number? = nil
		for _, card in cards do
			local share = if card.heldSince
				then math.min((os.clock() - card.heldSince) / card.prompt.HoldDuration, 1)
				else 0
			card.ring.set(share)
			local source = card.prompt.Parent
			if card.heldSince and source and CollectionService:HasTag(source, PILE_TAG) then
				bagShare = share
			end
		end
		if bagShare or filling then
			filling = bagShare ~= nil
			showBagFill(bagShare)
		end
	end)

	Players.LocalPlayer:GetAttributeChangedSignal("Down"):Connect(updateEnabled)
	Workspace:GetAttributeChangedSignal("HeistState"):Connect(updateEnabled)
	updateEnabled()
	Workspace:GetAttributeChangedSignal("DrillState"):Connect(place)

	Layout.watch(function(newMetrics)
		metrics = newMetrics
		place()
	end)
end

return ActionPrompts
