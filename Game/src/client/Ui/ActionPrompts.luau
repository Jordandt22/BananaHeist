--!strict
-- What you can do here: a key and a label on a computer or controller, a round button near the right
-- thumb on a touch screen. Draws every ProximityPrompt whose Style is Custom.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Build = require(script.Parent.Build)
local HeistText = require(script.Parent.HeistText)
local Icons = require(script.Parent.Icons)
local Layout = require(script.Parent.Layout)
local Theme = require(script.Parent.Theme)

local PILE_TAG = "BananaPile"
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
	heldSince: number?,
	connections: { RBXScriptConnection },
}

local ActionPrompts = {}

local cards: { Card } = {} -- in the order they appeared
local metrics: Layout.Metrics? = nil

local function getIcon(prompt: ProximityPrompt): (Icons.Icon, number)
	if string.find(prompt.Name, "Keycard") then
		return Icons.Card, 0
	elseif prompt.Name == "HelpUp" then
		return Icons.DownArrow, 180 -- pointing up
	end
	return Icons.Bag, 0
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
	local key = UserInputService:GetStringForKeyCode(prompt.KeyboardKeyCode)
	return Build.text({
		Name = "Key",
		AnchorPoint = Vector2.new(0.5, 0.5),
		FontFace = Theme.ExtraBold,
		Position = UDim2.fromScale(0.5, 0.5),
		Text = if key ~= "" then key else prompt.KeyboardKeyCode.Name,
		TextSize = 14,
	})
end

local function createPanel(
	prompt: ProximityPrompt,
	inputType: Enum.ProximityPromptInputType,
	ring: Build.Meter
): Frame
	createKey(prompt, inputType).Parent = ring.frame
	local words = Build.group({ Name = "Words", LayoutOrder = 1 }, {
		Build.list(Enum.FillDirection.Vertical, 0),
		Build.text({ FontFace = Theme.ExtraBold, Text = prompt.ActionText, TextSize = 14 }),
	})
	if prompt.HoldDuration > 0 then
		Build.text({
			LayoutOrder = 1,
			Text = "Hold",
			TextColor3 = Theme.TextDim,
			TextSize = 12,
			Parent = words,
		})
	end
	return Build.panel({ Name = "Action" }, 10, {
		Build.padding(9, 6),
		Build.list(Enum.FillDirection.Horizontal, 9),
		ring.frame,
		words,
	})
end

local function createTouchButton(prompt: ProximityPrompt, ring: Build.Meter): TextButton
	local source, rotation = getIcon(prompt)
	local label = Build.panel(
		{
			Name = "Label",
			AnchorPoint = Vector2.new(0.5, 1),
			Position = UDim2.new(0.5, 0, 0, -7),
		},
		9,
		{
			Build.padding(9, 4),
			Build.text({
				FontFace = Theme.ExtraBold,
				Text = HeistText.getTouchLabel(prompt.ActionText, prompt.HoldDuration),
				TextSize = 12,
			}),
		}
	)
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
		Build.icon(source, 30, Theme.Accent, {
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5),
			Rotation = rotation,
		}),
		label,
	})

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
	return button
end

local function place()
	if not metrics then
		return
	end
	for index, card in cards do
		card.scale.Scale = metrics.scale
		local before = index - 1
		if card.touch then
			local spot = metrics.thumb + TOUCH_SPOT * metrics.scale
			card.frame.Position =
				UDim2.fromOffset(spot.X - before * TOUCH_STEP * metrics.scale, spot.Y)
		else
			local spot = (DESKTOP_SPOT + Vector2.yAxis * before * DESKTOP_STEP) * metrics.scale
			card.frame.Position = UDim2.new(0.5, spot.X, 0.5, spot.Y)
		end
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
	local frame: GuiObject = if touch
		then createTouchButton(prompt, ring)
		else createPanel(prompt, inputType, ring)
	local scale = Instance.new("UIScale")
	scale.Parent = frame

	local card: Card = {
		prompt = prompt,
		frame = frame,
		scale = scale,
		ring = ring,
		touch = touch,
		heldSince = nil,
		connections = {},
	}
	table.insert(
		card.connections,
		prompt.PromptButtonHoldBegan:Connect(function()
			card.heldSince = os.clock()
		end)
	)
	table.insert(
		card.connections,
		prompt.PromptButtonHoldEnded:Connect(function()
			card.heldSince = nil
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

	Layout.watch(function(newMetrics)
		metrics = newMetrics
		place()
	end)
end

return ActionPrompts
