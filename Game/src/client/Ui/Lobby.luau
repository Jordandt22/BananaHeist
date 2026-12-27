--!strict
-- Before the heist: how many of the crew are ready, the button to be ready or not, and the countdown.
-- Who is ready is in the crew list (CrewPanel), what to do in the objective line (TopBar).
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Build = require(script.Parent.Build)
local HeistText = require(script.Parent.HeistText)
local Icons = require(script.Parent.Icons)
local Layout = require(script.Parent.Layout)
local Phase = require(script.Parent.Phase)
local Theme = require(script.Parent.Theme)
local Toolbar = require(script.Parent.Toolbar)

local WORDS = HeistText.Lobby
local COUNT_GAP = 8 -- under the objective
local PROMPT_GAP = 16 -- above the toolbar
-- The countdown panel, on a touch screen smaller and closer to the count. Roblox's text size is the
-- height of a line: the drawing's 62 and 48 times 1.36.
type CountdownStyle = { size: Vector2, number: number, gap: number }
local COUNTDOWN: CountdownStyle = { size = Vector2.new(134, 99), number = 84, gap = 38 }
local COUNTDOWN_TOUCH: CountdownStyle = { size = Vector2.new(125, 80), number = 65, gap = 11 }
-- The action button (ActionPrompts), from the top left corner of the aim button.
local TOUCH_SPOT = Vector2.new(-51, -128)
local TOUCH_SIZE = 64

local Lobby = {}

-- The key and the controller button of an action.
local function getKeys(action: InputAction): (Enum.KeyCode, Enum.KeyCode)
	local key, button = Enum.KeyCode.None, Enum.KeyCode.None
	for _, binding in action:GetChildren() do
		if binding:IsA("InputBinding") and binding.KeyCode ~= Enum.KeyCode.None then
			if string.find(binding.KeyCode.Name, "^Button") then
				button = binding.KeyCode
			else
				key = binding.KeyCode
			end
		end
	end
	return key, button
end

local function createCount(gui: ScreenGui): (Frame, UIScale, TextLabel)
	local scale = Instance.new("UIScale")
	local label = Build.text({ Name = "Text", LayoutOrder = 1, TextSize = 12 })
	local panel = Build.panel(
		{ Name = "ReadyCount", AnchorPoint = Vector2.new(0.5, 0), Visible = false, Parent = gui },
		9,
		{
			Build.padding(10, 5),
			Build.list(Enum.FillDirection.Horizontal, 6),
			scale,
			Build.icon(Icons.Tick, 12, Theme.Accent),
			label,
		}
	)
	return panel, scale, label
end

local function createCountdown(gui: ScreenGui): (Frame, UIScale, TextLabel)
	local scale = Instance.new("UIScale")
	local number = Build.text({
		Name = "Number",
		AnchorPoint = Vector2.new(0.5, 1),
		FontFace = Theme.ExtraBold,
		Position = UDim2.new(0.5, 0, 1, 3), -- the line has room under the digits
	})
	local panel = Build.panel(
		{
			Name = "Countdown",
			AnchorPoint = Vector2.new(0.5, 0),
			AutomaticSize = Enum.AutomaticSize.None,
			Visible = false,
			Parent = gui,
		},
		10,
		{
			scale,
			Build.text({
				Name = "Title",
				AnchorPoint = Vector2.new(0.5, 0),
				Position = UDim2.new(0.5, 0, 0, 10),
				Text = WORDS.startsIn,
				TextColor3 = Theme.TextDim,
				TextSize = 12,
			}),
			number,
		}
	)
	return panel, scale, number
end

-- For a computer or controller. Returns a function that draws it for ready or not.
local function createPrompt(
	gui: ScreenGui,
	action: InputAction
): (Frame, UIScale, (ready: boolean) -> ())
	local scale = Instance.new("UIScale")
	local key, setKey = Build.key(getKeys(action))
	key.LayoutOrder = 4
	local tick = Build.icon(Icons.Tick, 14, Theme.Accent, { Name = "Tick", LayoutOrder = 1 })
	local words = Build.text({ Name = "Words", FontFace = Theme.ExtraBold, TextSize = 14 })
	local line = Build.make("Frame", {
		Name = "Line",
		BackgroundColor3 = Theme.Line,
		BackgroundTransparency = Theme.LineTransparency,
		BorderSizePixel = 0,
		LayoutOrder = 3,
		Size = UDim2.fromOffset(1, 16),
	})
	local cancel = Build.text({
		Name = "Cancel",
		LayoutOrder = 5,
		Text = WORDS.cancel,
		TextColor3 = Theme.TextDim,
		TextSize = 12,
	})
	local panel = Build.panel(
		{ Name = "ReadyPrompt", AnchorPoint = Vector2.new(0.5, 1), Visible = false, Parent = gui },
		10,
		{
			Build.padding(11, 6),
			Build.list(Enum.FillDirection.Horizontal, 9),
			scale,
			tick,
			words,
			line,
			key,
			cancel,
		}
	)
	return panel,
		scale,
		function(ready)
			tick.Visible, line.Visible, cancel.Visible = ready, ready, ready
			words.Text = if ready then WORDS.isReady else WORDS.readyUp
			words.LayoutOrder = if ready then 2 else 5 -- after the key until you are ready
			setKey(not ready)
		end
end

-- For a touch screen: the action button, with a tick or a cross.
local function createTouchButton(
	gui: ScreenGui,
	action: InputAction
): (TextButton, UIScale, (ready: boolean) -> ())
	local scale = Instance.new("UIScale")
	local edge = Build.edge()
	Build.light(edge, Theme.Accent)
	local words =
		Build.text({ FontFace = Theme.ExtraBold, TextColor3 = Theme.Accent, TextSize = 12 })
	local icon = Build.icon(Icons.Tick, 32, nil, {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
	})
	local button = Build.make("TextButton", {
		Name = "ReadyButton",
		AutoButtonColor = false,
		BackgroundColor3 = Theme.Panel,
		BackgroundTransparency = Theme.PanelTransparency,
		Size = UDim2.fromOffset(TOUCH_SIZE, TOUCH_SIZE),
		Text = "",
		Visible = false,
		Parent = gui,
	}, {
		Build.circle(),
		edge,
		scale,
		icon,
		Build.panel({
			Name = "Label",
			AnchorPoint = Vector2.new(0.5, 1),
			Position = UDim2.new(0.5, 0, 0, -7),
		}, 9, { Build.padding(9, 4), words }),
	})
	Build.make("InputBinding", { Name = "TouchBinding", UIButton = button, Parent = action })
	return button,
		scale,
		function(ready)
			Icons.apply(icon, if ready then Icons.Cross else Icons.Tick)
			words.Text = if ready then WORDS.cancel else WORDS.ready
		end
end

-- `objective` is the panel the count sits under. `action` makes you ready, and not ready again.
function Lobby.mount(gui: ScreenGui, objective: Frame, action: InputAction)
	local player = Players.LocalPlayer
	local count, countScale, countText = createCount(gui)
	local countdown, countdownScale, number = createCountdown(gui)
	local prompt, promptScale, setPrompt = createPrompt(gui, action)
	local button, buttonScale, setButton = createTouchButton(gui, action)

	local function render()
		local gathering = Phase.isGathering()
		local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
		local canPress = gathering and player:GetAttribute("AtGatherSpot") == true
		count.Visible = gathering
		prompt.Visible = canPress and not touch
		button.Visible = canPress and touch
		local startAt = Workspace:GetAttribute("StartAt")
		countdown.Visible = gathering and type(startAt) == "number"
		if not gathering then
			return
		end
		local players, ready = Players:GetPlayers(), 0
		for _, other in players do
			ready += if other:GetAttribute("Ready") == true then 1 else 0
		end
		countText.Text = HeistText.getReadyCount(ready, #players)
		if type(startAt) == "number" then
			local left = startAt - Workspace:GetServerTimeNow()
			number.Text = tostring(math.max(math.ceil(left), 1))
		end
	end
	RunService.Heartbeat:Connect(render)

	local function draw()
		local ready = player:GetAttribute("Ready") == true
		setPrompt(ready)
		setButton(ready)
	end
	player:GetAttributeChangedSignal("Ready"):Connect(draw)
	draw()

	local metrics: Layout.Metrics? = nil
	local function place()
		if not metrics then
			return
		end
		local scale = metrics.scale
		local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
		for _, item in { countScale, countdownScale, promptScale, buttonScale } do
			item.Scale = scale
		end
		-- One under the other, however many lines the objective has.
		local style = if touch then COUNTDOWN_TOUCH else COUNTDOWN
		local y = objective.Position.Y.Offset + objective.AbsoluteSize.Y + COUNT_GAP * scale
		count.Position = UDim2.new(0.5, 0, 0, y)
		countdown.Position = UDim2.new(0.5, 0, 0, y + count.AbsoluteSize.Y + style.gap * scale)
		countdown.Size = UDim2.fromOffset(style.size.X, style.size.Y)
		number.TextSize = style.number
		prompt.Position = UDim2.new(0.5, 0, 1, -(Toolbar.getTop(touch) + PROMPT_GAP) * scale)
		local spot = metrics.thumb + TOUCH_SPOT * scale
		button.Position = UDim2.fromOffset(spot.X, spot.Y)
	end
	for _, panel in { objective, count } do
		panel:GetPropertyChangedSignal("AbsoluteSize"):Connect(place)
	end
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(function()
		place()
		draw() -- the key or the controller button
	end)
	Layout.watch(function(newMetrics)
		metrics = newMetrics
		place()
	end)
end

return Lobby
