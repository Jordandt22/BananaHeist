--!strict
-- Just above the toolbar while you drill the vault door: how far it is, how hot the drill is and what to
-- do about it. It stays while you stand at an overheated drill, and for a moment once the door is open.
-- On a computer or controller its bottom row takes the place of the action prompt (see ActionPrompts).
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local DrillConfig = require(ReplicatedStorage.Shared.Config.DrillConfig)
local DrillRules = require(ReplicatedStorage.Shared.DrillRules)
local Build = require(script.Parent.Build)
local Controls = require(script.Parent.Controls)
local HeistText = require(script.Parent.HeistText)
local Icons = require(script.Parent.Icons)
local Layout = require(script.Parent.Layout)
local Theme = require(script.Parent.Theme)
local Toolbar = require(script.Parent.Toolbar)

local START_DRILL = "StartDrill" -- the name of the prompt on the door
local ACTION_KEY = Enum.KeyCode.E
local ACTION_BUTTON = Enum.KeyCode.ButtonX

local WIDTH = 348
local WIDTH_TOUCH = 300
local SHORT_TITLE_BELOW = 270 -- of the width
local GAP = 10 -- to the toolbar and to the thumb buttons
local PADDING = 12
local FLAME_SIZE = 14
local BLOCKS: Build.BlockStyle = { count = 12, size = Vector2.new(8, 9), gap = 3 }

local DONE_SECONDS = 3
local SWITCH_SECONDS = 0.3 -- between the drill stopping and the restart prompt showing up

type Look = "Heating" | "Cool" | "Overheated" | "Done"
type Style = { color: Color3?, hintColor: Color3, hasKey: boolean, keyLit: boolean }
local STYLES: { [Look]: Style } = {
	Heating = { hintColor = Theme.TextDim, hasKey = true, keyLit = false },
	Cool = { color = Theme.Accent, hintColor = Theme.Accent, hasKey = true, keyLit = true },
	Overheated = { color = Theme.Danger, hintColor = Theme.Danger, hasKey = true, keyLit = true },
	Done = { hintColor = Theme.TextDim, hasKey = false, keyLit = false },
}

local DrillPanel = {}

local function createHeader(): (Frame, TextLabel, TextLabel)
	local title = Build.text({
		Name = "Title",
		AnchorPoint = Vector2.new(0, 0.5),
		FontFace = Theme.ExtraBold,
		Position = UDim2.new(0, 27, 0.5, 0),
		TextSize = 13,
	})
	local percent = Build.text({
		Name = "Percent",
		AnchorPoint = Vector2.new(1, 0.5),
		FontFace = Theme.ExtraBold,
		Position = UDim2.fromScale(1, 0.5),
		TextColor3 = Theme.TextDim,
		TextSize = 13,
	})
	local header = Build.make("Frame", {
		Name = "Header",
		BackgroundTransparency = 1,
		LayoutOrder = 1,
		Size = UDim2.new(1, 0, 0, 20),
	}, { Build.icon(Icons.Drill, 20), title, percent })
	return header, title, percent
end

-- Twelve blocks that share the width of the panel.
local function createProgress(): Build.Meter
	local meter = Build.blocks(Theme.Text, BLOCKS)
	meter.frame.AutomaticSize = Enum.AutomaticSize.None
	meter.frame.LayoutOrder = 2
	meter.frame.Size = UDim2.new(1, 0, 0, BLOCKS.size.Y)
	local list = meter.frame:FindFirstChildOfClass("UIListLayout") :: UIListLayout
	list.HorizontalFlex = Enum.UIFlexAlignment.Fill
	return meter
end

-- A piece of the heat bar, from one share of it to another.
local function createZone(name: string, from: number, to: number, color: Color3): Frame
	return Build.make("Frame", {
		Name = name,
		BackgroundColor3 = color,
		BackgroundTransparency = 0.5,
		BorderSizePixel = 0,
		Position = UDim2.fromScale(from, 0),
		Size = UDim2.fromScale(to - from, 1),
	}, { Build.corner(3) })
end

local function createHeat(): (Frame, ImageLabel, Frame)
	local flame = Build.icon(Icons.Flame, FLAME_SIZE)
	local fill = Build.make("Frame", {
		Name = "Fill",
		BorderSizePixel = 0,
		ZIndex = 2,
	}, { Build.corner(3) })
	local mark = Build.make("Frame", {
		Name = "CoolFrom",
		BackgroundColor3 = Theme.Accent,
		BorderSizePixel = 0,
		Position = UDim2.fromScale(DrillConfig.CoolFrom, 0),
		Size = UDim2.new(0, 2, 1, 0),
		ZIndex = 3,
	})
	local left = FLAME_SIZE + 6
	local bar = Build.make("Frame", {
		Name = "Bar",
		AnchorPoint = Vector2.new(0, 0.5),
		BackgroundColor3 = Theme.Empty,
		BackgroundTransparency = Theme.EmptyTransparency,
		BorderSizePixel = 0,
		Position = UDim2.new(0, left, 0.5, 0),
		Size = UDim2.new(1, -left, 0, 11),
	}, {
		Build.corner(3),
		createZone("CoolZone", DrillConfig.CoolFrom, DrillConfig.OverheatAt, Theme.Accent),
		createZone("HotZone", DrillConfig.OverheatAt, 1, Theme.Danger),
		fill,
		mark,
	})
	local row = Build.make("Frame", {
		Name = "Heat",
		BackgroundTransparency = 1,
		LayoutOrder = 3,
		Size = UDim2.new(1, 0, 0, FLAME_SIZE),
	}, { flame, bar })
	return row, flame, fill
end

-- The key and what it does. Returns a function that draws it for a look.
local function createHint(): (Frame, (style: Style, text: string, holdToo: boolean) -> ())
	local key, setKey = Build.key(ACTION_KEY, ACTION_BUTTON)
	local hint = Build.text({ Name = "Hint", LayoutOrder = 1, TextSize = 13 })
	hint.FontFace = Theme.ExtraBold
	local hold = Build.text({
		Name = "Hold",
		LayoutOrder = 2,
		Text = "Hold",
		TextColor3 = Theme.TextDim,
		TextSize = 12,
	})
	local row = Build.group({ Name = "Hint", LayoutOrder = 4 }, {
		Build.list(Enum.FillDirection.Horizontal, 8),
		-- As high as the key, so the panel keeps its size without one.
		Build.make("UISizeConstraint", { MinSize = Vector2.new(0, Build.KeySize.Y) }),
		key,
		hint,
		hold,
	})

	return row,
		function(style, text, holdToo)
			key.Visible = style.hasKey
			setKey(style.keyLit)
			hint.Text = text
			hint.TextColor3 = style.hintColor
			hold.Visible = holdToo
		end
end

function DrillPanel.mount(gui: ScreenGui)
	local player = Players.LocalPlayer
	local edge = Build.edge()
	local scale = Instance.new("UIScale")
	local header, title, percent = createHeader()
	local progress = createProgress()
	local heatRow, flame, fill = createHeat()
	local hintRow, setHint = createHint()
	local panel = Build.panel(
		{
			Name = "Drill",
			AnchorPoint = Vector2.new(0.5, 1),
			AutomaticSize = Enum.AutomaticSize.Y,
			Visible = false,
			Parent = gui,
		},
		10,
		{
			Build.padding(PADDING, 9),
			Build.list(Enum.FillDirection.Vertical, 7),
			scale,
			header,
			progress.frame,
			heatRow,
			hintRow,
		},
		edge
	)

	local restart: ProximityPrompt? = nil -- the prompt on the door, while you can reach it
	local heldSince: number? = nil
	local lastDrilled = -math.huge
	local doneUntil = -math.huge

	local function getHeat(): number
		local coldAt = Workspace:GetAttribute("DrillColdAt")
		if type(coldAt) ~= "number" then
			return 0
		end
		return DrillRules.getHeat(Workspace:GetServerTimeNow() - coldAt, DrillConfig)
	end

	local function getLook(heat: number): Look?
		local now = os.clock()
		if
			player:GetAttribute("Down") == true
			or Workspace:GetAttribute("HeistState") ~= "Playing"
		then
			return nil
		elseif now < doneUntil then
			return "Done"
		elseif player:GetAttribute("Drilling") == true then
			lastDrilled = now
			return if heat >= DrillConfig.CoolFrom then "Cool" else "Heating"
		elseif
			Workspace:GetAttribute("DrillState") == "Overheated"
			and (restart ~= nil or now - lastDrilled < SWITCH_SECONDS)
		then
			return "Overheated"
		end
		return nil
	end

	-- The bar runs back to cold while you hold the button to restart.
	local function getShownHeat(look: Look, heat: number): number
		if look == "Done" then
			return 0
		elseif look ~= "Overheated" then
			return heat
		elseif restart and heldSince then
			return 1 - math.min((os.clock() - heldSince) / restart.HoldDuration, 1)
		end
		return 1
	end

	local shownLook: Look? = nil
	local shortTitle = false
	local function draw(look: Look)
		local words, style = HeistText.Drill, STYLES[look]
		local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
		title.Text = if look == "Overheated"
			then words.overheated
			elseif shortTitle then words.shortTitle
			else words.title
		Build.light(edge, style.color)
		flame.ImageColor3 = style.color or Theme.Text
		fill.BackgroundColor3 = style.color or Theme.Text
		-- On a touch screen the action button does this.
		hintRow.Visible = not (touch and style.hasKey)
		local text = if look == "Heating"
			then words.heating
			elseif look == "Cool" then words.cool
			elseif look == "Done" then words.done
			else words.restart
		setHint(style, text, look == "Overheated")
	end

	RunService.RenderStepped:Connect(function()
		local heat = getHeat()
		local look = getLook(heat)
		panel.Visible = look ~= nil
		if look then
			if look ~= shownLook then
				draw(look)
			end
			local share = if look == "Done" then 1 else Workspace:GetAttribute("DrillProgress") or 0
			progress.set(share)
			percent.Text = `{math.floor(share * 100 + 0.5)}%`
			local shownHeat = getShownHeat(look, heat)
			fill.Size = UDim2.fromScale(shownHeat, 1)
			fill.Visible = shownHeat > 0.01
		end
		shownLook = look
	end)

	ProximityPromptService.PromptShown:Connect(function(prompt)
		if prompt.Name == START_DRILL then
			restart = prompt
		end
	end)
	ProximityPromptService.PromptHidden:Connect(function(prompt)
		if prompt == restart then
			restart, heldSince = nil, nil
		end
	end)
	ProximityPromptService.PromptButtonHoldBegan:Connect(function(prompt)
		if prompt == restart then
			heldSince = os.clock()
		end
	end)
	ProximityPromptService.PromptButtonHoldEnded:Connect(function(prompt)
		if prompt == restart then
			heldSince = nil
		end
	end)
	Workspace:GetAttributeChangedSignal("DrillState"):Connect(function()
		local done = Workspace:GetAttribute("DrillState") == "Done"
		local mine = os.clock() - lastDrilled < 1
		doneUntil = if done and mine then os.clock() + DONE_SECONDS else -math.huge
	end)

	local metrics: Layout.Metrics? = nil
	local function place()
		if not metrics then
			return
		end
		local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
		local width = WIDTH
		if touch then
			-- In the middle, and clear of the thumb buttons.
			local buttons = metrics.thumb.X + Controls.LeftmostSpot * metrics.scale
			local room = (buttons - metrics.size.X / 2) * 2 / metrics.scale - 2 * GAP
			width = math.min(WIDTH_TOUCH, room)
		end
		shortTitle = width < SHORT_TITLE_BELOW
		shownLook = nil -- draw it again
		scale.Scale = metrics.scale
		panel.Size = UDim2.fromOffset(width, 0)
		panel.Position = UDim2.new(0.5, 0, 1, -(Toolbar.getTop(touch) + GAP) * metrics.scale)
	end
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(place)
	Layout.watch(function(newMetrics)
		metrics = newMetrics
		place()
	end)
end

return DrillPanel
