--!strict
-- "Heist complete": the one screen in the cartoon bank theme. Shows the bags, the time (the workspace
-- attribute "HeistSeconds"), the wanted level, and beside them what you earned. Sizes are those of the
-- 1280 x 720 mockup. No buttons: the crew goes back to the lobby by itself.
-- Reads the player attributes "Earned" and "Money". They are empty when nothing is saved for you; the
-- panel is then narrower, without the earnings.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local MoneyConfig = require(ReplicatedStorage.Shared.Config.MoneyConfig)
local StarConfig = require(ReplicatedStorage.Shared.Config.StarConfig)
local Money = require(ReplicatedStorage.Shared.Money)
local Build = require(script.Parent.Build)
local HeistText = require(script.Parent.HeistText)
local Icons = require(script.Parent.Icons)
local Layout = require(script.Parent.Layout)
local Motion = require(script.Parent.Motion)

local INK = Color3.fromHex("#2B1D14")
local GOLD_DARK = Color3.fromHex("#B97A12")
local GREEN = Color3.fromHex("#2E8B57")
local FONT = Font.fromEnum(Enum.Font.FredokaOne)

local CARD_X, CARD_Y = 60, 64
local LEDGER_X, LEDGER_WIDTH = 37, 466 -- inside the card, the same on both sides
local EARNINGS_WIDTH, EARNINGS_HEIGHT = 310, 174
local EARNINGS_GAP = 16
local PAPER_INSET = 10
local LEDGER_Y = 177 -- inside the card
local ROW_HEIGHT = 54
local BELOW_LEDGER = 58 -- the wavy band and the edge

local WinPanel = {}

local function shade(top: string, bottom: string): UIGradient
	return Build.make("UIGradient", {
		Color = ColorSequence.new(Color3.fromHex(top), Color3.fromHex(bottom)),
		Rotation = 90,
	})
end

local function put(
	image: ImageLabel,
	x: number,
	y: number,
	width: number,
	height: number,
	zIndex: number,
	parent: Instance
)
	image.Position = UDim2.fromOffset(x, y)
	image.Size = UDim2.fromOffset(width, height)
	image.ZIndex = zIndex
	image.Parent = parent
end

-- A filled plate inside another, the same distance from every side except the bottom.
local function layer(
	name: string,
	inset: number,
	bottom: number,
	radius: number,
	color: Color3,
	zIndex: number
): Frame
	return Build.make("Frame", {
		Name = name,
		BackgroundColor3 = color,
		BorderSizePixel = 0,
		Position = UDim2.fromOffset(inset, inset),
		Size = UDim2.new(1, -2 * inset, 1, -inset - bottom),
		ZIndex = zIndex,
	}, { Build.corner(radius) })
end

local function text(words: string, size: number, properties: Build.Properties?): TextLabel
	local all: Build.Properties =
		{ FontFace = FONT, Text = words, TextColor3 = INK, TextSize = size }
	for name, value in properties or {} do
		all[name] = value
	end
	return Build.text(all)
end

-- The card and the paper on it, which cuts off what is too big for it.
local function createCard(width: number, height: number): (Frame, Frame)
	local trim = layer("Trim", 5, 12, 23, Color3.new(1, 1, 1), 2)
	shade("#FFE596", "#D99A1E").Parent = trim
	local face = layer("Face", PAPER_INSET, 17, 18, Color3.new(1, 1, 1), 4)
	face.ClipsDescendants = true
	shade("#FFFAEA", "#F5E0A6").Parent = face
	Build.make("ImageLabel", {
		Name = "Grain",
		BackgroundTransparency = 1,
		Image = Icons.PaperGrain,
		ImageTransparency = 0.5,
		ScaleType = Enum.ScaleType.Tile,
		Size = UDim2.fromScale(1, 1),
		TileSize = UDim2.fromOffset(128, 128),
		Parent = face,
	}, { Build.corner(18) })
	local card = Build.make("Frame", {
		Name = "Card",
		BackgroundColor3 = INK,
		BorderSizePixel = 0,
		Position = UDim2.fromOffset(CARD_X, CARD_Y),
		Size = UDim2.fromOffset(width, height),
	}, {
		Build.corner(28),
		layer("Lip", 5, 5, 23, Color3.fromHex("#D2B165"), 1),
		trim,
		layer("Line", 9, 16, 19, Color3.fromHex("#8A5A12"), 3),
		face,
	})
	return card, face
end

local function createRibbon(width: number): Frame
	local face = layer("Face", 4, 14, 8, Color3.new(1, 1, 1), 2)
	shade("#45B37A", "#27804F").Parent = face
	local gloss = Build.make("Frame", {
		Name = "Gloss",
		BackgroundColor3 = Color3.new(1, 1, 1),
		BorderSizePixel = 0,
		Position = UDim2.fromOffset(6, 6),
		Size = UDim2.new(1, -12, 0, 30),
		ZIndex = 3,
	}, {
		Build.corner(7),
		Build.make("UIGradient", { Rotation = 90, Transparency = NumberSequence.new(0.38, 0.96) }),
	})
	local function title(y: number, color: Color3, transparency: number, zIndex: number)
		return text("HEIST COMPLETE!", 40, {
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.new(0.5, 0, 0.5, y - 2),
			TextColor3 = color,
			TextTransparency = transparency,
			ZIndex = zIndex,
		})
	end
	return Build.make("Frame", {
		Name = "Ribbon",
		BackgroundColor3 = INK,
		BorderSizePixel = 0,
		Position = UDim2.fromOffset(38, 110),
		Size = UDim2.fromOffset(width, 75),
		ZIndex = 4,
	}, {
		Build.corner(12),
		layer("Lip", 4, 4, 8, Color3.fromHex("#17583A"), 1),
		face,
		gloss,
		title(3, INK, 0.4, 4),
		title(0, Color3.new(1, 1, 1), 0, 5),
	})
end

local function createRow(order: number, label: string, value: Instance): Frame
	local row = Build.make("Frame", {
		Name = label,
		BackgroundTransparency = 1,
		LayoutOrder = order,
		Size = UDim2.new(1, 0, 0, ROW_HEIGHT),
	}, {
		text(label, 21, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromScale(0, 0.5) }),
		Build.group({
			Name = "Value",
			AnchorPoint = Vector2.new(1, 0.5),
			Position = UDim2.fromScale(1, 0.5),
		}, { Build.list(Enum.FillDirection.Horizontal, 5), value }),
	})
	if order > 1 then
		-- The dashed line above.
		local dashes = Build.make("Frame", {
			Name = "Dashes",
			BackgroundTransparency = 1,
			ClipsDescendants = true,
			Position = UDim2.fromOffset(0, -1),
			Size = UDim2.new(1, 0, 0, 2),
			Parent = row,
		}, { Build.list(Enum.FillDirection.Horizontal, 4) })
		for _ = 1, 44 do
			Build.make("Frame", {
				BackgroundColor3 = GOLD_DARK,
				BorderSizePixel = 0,
				Size = UDim2.fromOffset(6, 2),
				Parent = dashes,
			})
		end
	end
	return row
end

-- The sunken box that the numbers are in.
local function createLedger(name: string, x: number, width: number, height: number): Frame
	return Build.make("Frame", {
		Name = name,
		BackgroundColor3 = Color3.fromHex("#EFDA9E"),
		BackgroundTransparency = 0.38,
		BorderSizePixel = 0,
		Position = UDim2.fromOffset(x, LEDGER_Y),
		Size = UDim2.fromOffset(width, height),
		ZIndex = 6,
	}, {
		Build.corner(14),
		Build.padding(18, 6),
		Build.make("UIStroke", {
			ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
			BorderStrokePosition = Enum.BorderStrokePosition.Inner,
			Color = GOLD_DARK,
			Thickness = 2,
		}),
	})
end

-- What this heist paid you, how it adds up, and what you have now.
local function createEarnings(earned: number, total: number, bags: number): Frame
	local function line(words: string, size: number, y: number, properties: Build.Properties?)
		local label = text(words, size, properties)
		label.AnchorPoint = Vector2.new(0.5, 0.5)
		label.Position = UDim2.new(0.5, 0, 0, y)
		return label
	end
	local box = createLedger(
		"Earnings",
		LEDGER_X + LEDGER_WIDTH + EARNINGS_GAP,
		EARNINGS_WIDTH,
		EARNINGS_HEIGHT
	)
	line("Each crew member earns", 18, 18).Parent = box
	line(Money.format(earned), 48, 55, { Name = "Earned", TextColor3 = GREEN }).Parent = box
	line(
		`{HeistText.countBags(bags)} x {Money.format(MoneyConfig.BagPay)}`,
		17,
		91,
		{ Name = "Sum", TextTransparency = 0.35 }
	).Parent =
		box
	-- Shrinks when someone is very rich.
	local have = text(Money.format(total), 25, {
		AutomaticSize = Enum.AutomaticSize.None,
		Size = UDim2.fromOffset(128, 28),
		TextScaled = true,
		TextXAlignment = Enum.TextXAlignment.Right,
	})
	Build.make("UITextSizeConstraint", { MaxTextSize = 25, Parent = have })
	local row = createRow(2, "You now have", have)
	row.Position = UDim2.fromOffset(0, 111)
	row.Parent = box
	return box
end

local function fill(panel: Frame)
	local player = Players.LocalPlayer
	local earned, total = player:GetAttribute("Earned"), player:GetAttribute("Money")
	local bagCount = Workspace:GetAttribute("BagsInVan") or 0
	local seconds = Workspace:GetAttribute("HeistSeconds")
	local rows: { Frame } = {}

	local bags = text(tostring(bagCount), 25, { LayoutOrder = 1 })
	local bagRow = createRow(1, "Bags in the van", bags)
	Build.icon(Icons.WinBag, 30, nil, { Parent = bags.Parent })
	table.insert(rows, bagRow)
	if type(seconds) == "number" then
		table.insert(rows, createRow(2, "Time", text(HeistText.formatTime(seconds), 25)))
	end
	local level = Workspace:GetAttribute("Stars") or 0
	local stars = Build.group({}, { Build.list(Enum.FillDirection.Horizontal, 2) })
	for index = 1, StarConfig.MaxStars do
		local source = if index <= level then Icons.WinStarOn else Icons.WinStarOff
		Build.icon(source, 32, nil, { LayoutOrder = index, Parent = stars })
	end
	table.insert(rows, createRow(3, "Wanted level", stars))

	local ledgerHeight = #rows * ROW_HEIGHT + 12
	local cardWidth = LEDGER_X * 2 + LEDGER_WIDTH
	local earnings: Frame? = nil
	if type(earned) == "number" and type(total) == "number" then
		earnings = createEarnings(earned, total, bagCount)
		cardWidth += EARNINGS_GAP + EARNINGS_WIDTH
		ledgerHeight = math.max(ledgerHeight, EARNINGS_HEIGHT)
	end
	local width = cardWidth + CARD_X * 2
	local ribbonWidth = width - 76
	local cardHeight = LEDGER_Y + ledgerHeight + BELOW_LEDGER
	local cardBottom = CARD_Y + cardHeight
	panel.Size = UDim2.fromOffset(width, cardBottom + 30)

	local shadow = Build.make("Frame", {
		Name = "Shadow",
		BackgroundColor3 = INK,
		BorderSizePixel = 0,
		Position = UDim2.fromOffset(CARD_X, CARD_Y + 8),
		Size = UDim2.fromOffset(cardWidth, cardHeight),
		ZIndex = 0,
		Parent = panel,
	}, { Build.corner(28) })
	shadow.ZIndex = 0
	local card, paper = createCard(cardWidth, cardHeight)
	card.ZIndex = 1
	card.Parent = panel

	put(
		Build.icon(Icons.WinRosette, 300),
		120 - PAPER_INSET,
		LEDGER_Y + ledgerHeight / 2 - 150 - PAPER_INSET,
		300,
		300,
		5,
		paper
	)
	put(
		Build.icon(Icons.WinGuilloche, 18),
		(cardWidth - 390) / 2,
		cardHeight - 42,
		390,
		18,
		5,
		card
	)
	for _, x in { 20, cardWidth - 32 } do
		for _, y in { 20, cardHeight - 40 } do
			put(Build.icon(Icons.WinRivet, 12), x, y, 12, 12, 6, card)
		end
	end
	text("The bananas are in the van.", 20, {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromOffset(cardWidth / 2, 150),
		ZIndex = 6,
		Parent = card,
	})
	local ledger = createLedger("Ledger", LEDGER_X, LEDGER_WIDTH, ledgerHeight)
	Build.list(Enum.FillDirection.Vertical, 0).Parent = ledger
	for _, row in rows do
		row.Parent = ledger
	end
	ledger.Parent = card
	if earnings then
		earnings.Parent = card
	end

	put(Build.icon(Icons.WinTailLeft, 72), 8, 126, 58, 72, 2, panel)
	put(Build.icon(Icons.WinTailRight, 72), width - 66, 126, 58, 72, 2, panel)
	Build.make("Frame", {
		Name = "RibbonShadow",
		BackgroundColor3 = INK,
		BorderSizePixel = 0,
		Position = UDim2.fromOffset(38, 115),
		Size = UDim2.fromOffset(ribbonWidth, 75),
		ZIndex = 3,
		Parent = panel,
	}, { Build.corner(12) })
	createRibbon(ribbonWidth).Parent = panel
	put(Build.icon(Icons.WinSeal, 96), width / 2 - 48, 8, 96, 101, 5, panel)
	put(Build.icon(Icons.WinBananas, 84), 8, cardBottom - 66, 84, 76, 5, panel)
	put(Build.icon(Icons.WinCoin, 46), width - 104, cardBottom - 34, 46, 46, 5, panel)
	put(Build.icon(Icons.WinCoin, 46), width - 74, cardBottom - 26, 46, 46, 5, panel)
	put(Build.icon(Icons.WinCoin, 50), width - 94, cardBottom - 58, 50, 50, 5, panel)
end

function WinPanel.mount(gui: ScreenGui, scrimGui: ScreenGui)
	local scrim = Build.make("Frame", {
		Name = "WinScrim",
		BackgroundColor3 = INK,
		BackgroundTransparency = 0.38,
		BorderSizePixel = 0,
		Size = UDim2.fromScale(1, 1),
		Visible = false,
		Parent = scrimGui,
	})
	local fit = Instance.new("UIScale")
	local holder = Build.make("Frame", {
		Name = "WinPanel",
		AnchorPoint = Vector2.new(0.5, 0.5),
		BackgroundTransparency = 1,
		Position = UDim2.fromScale(0.5, 0.5),
		Visible = false,
		Parent = gui,
	}, { fit })
	local screen = Vector2.new(1280, 720)

	local function resize()
		local size = holder.Size
		local width, height = math.max(size.X.Offset, 1), math.max(size.Y.Offset, 1)
		fit.Scale =
			math.min(screen.Y * 0.94 / height, screen.X * 0.98 / width, math.max(screen.Y / 720, 1))
	end
	local function render()
		local won = Workspace:GetAttribute("HeistState") == "Won"
		scrim.Visible = won
		holder.Visible = won
		local old = holder:FindFirstChild("Panel")
		if old then
			old:Destroy()
		end
		if won then
			local pop = Instance.new("UIScale")
			local panel = Build.make("Frame", {
				Name = "Panel",
				AnchorPoint = Vector2.new(0.5, 0.5),
				BackgroundTransparency = 1,
				Position = UDim2.fromScale(0.5, 0.5),
			}, { pop })
			fill(panel)
			holder.Size = panel.Size
			panel.Parent = holder
			resize()
			Motion.pop(pop)
		end
	end
	Workspace:GetAttributeChangedSignal("HeistState"):Connect(render)
	-- In case one arrives just after the state.
	local function renderAgain()
		if holder.Visible then
			render()
		end
	end
	Workspace:GetAttributeChangedSignal("HeistSeconds"):Connect(renderAgain)
	for _, name in { "Earned", "Money" } do
		Players.LocalPlayer:GetAttributeChangedSignal(name):Connect(renderAgain)
	end
	render()

	Layout.watch(function(metrics)
		screen = metrics.size
		resize()
	end)
end

return WinPanel
