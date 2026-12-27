--!strict
-- The loading screen's look: bank green with a glow, the title, the monkey, one line of words and a bar.
-- Two styles in the pixels of their mockup, DESKTOP (1280 x 720) and PHONE (844 x 390).
-- It runs before the rest of the game has arrived, so it needs nothing from outside this folder.
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local MONKEY = "rbxassetid://72468479693075"

local FONT = Font.fromEnum(Enum.Font.FredokaOne)
local GREEN = Color3.fromHex("#1E6640")
local GLOW = Color3.fromHex("#42A36E")
local BANANA = Color3.fromHex("#FFD23F")
local GOLD = Color3.fromHex("#F2B632")
local PAPER = Color3.fromHex("#FFF6DC")
local INK = Color3.fromHex("#2B1D14")

local ORDER = 100 -- in front of the whole UI
local SMALLEST_DESKTOP = 0.7 -- smaller than this, the phone style reads better
local SMALLEST_TEXT = 12
local FILL = TweenInfo.new(0.4, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local FADE = TweenInfo.new(0.35, Enum.EasingStyle.Linear)

type Style = {
	canvas: Vector2,
	line: { inset: number, thickness: number, radius: number },
	glow: { center: Vector2, size: Vector2 },
	title: { center: Vector2, size: number, shadow: number },
	monkey: { at: Vector2, size: Vector2 },
	floor: { at: Vector2, size: Vector2 }, -- the shadow under the monkey
	words: { center: Vector2, size: number },
	bar: { at: Vector2, size: Vector2 },
}

local DESKTOP: Style = {
	canvas = Vector2.new(1280, 720),
	line = { inset = 24, thickness = 3, radius = 20 },
	glow = { center = Vector2.new(640, 376), size = Vector2.new(1104, 624) },
	title = { center = Vector2.new(640, 125), size = 88, shadow = 5 },
	monkey = { at = Vector2.new(535, 196), size = Vector2.new(209, 320) },
	floor = { at = Vector2.new(550, 503), size = Vector2.new(180, 21) },
	words = { center = Vector2.new(640, 560), size = 22 },
	bar = { at = Vector2.new(380, 588), size = Vector2.new(520, 22) },
}
local PHONE: Style = {
	canvas = Vector2.new(844, 390),
	line = { inset = 12, thickness = 2, radius = 12 },
	glow = { center = Vector2.new(228, 213), size = Vector2.new(600, 270) },
	title = { center = Vector2.new(552, 110), size = 54, shadow = 3 },
	monkey = { at = Vector2.new(146, 78), size = Vector2.new(164, 250) },
	floor = { at = Vector2.new(157, 317), size = Vector2.new(141, 17) },
	words = { center = Vector2.new(552, 185), size = 16 },
	bar = { at = Vector2.new(362, 208), size = Vector2.new(380, 18) },
}

-- How see-through the glow is from its middle to its edge, measured from the mockup.
local GLOW_FADE = NumberSequence.new({
	NumberSequenceKeypoint.new(0, 0),
	NumberSequenceKeypoint.new(0.12, 0.05),
	NumberSequenceKeypoint.new(0.29, 0.36),
	NumberSequenceKeypoint.new(0.46, 0.6),
	NumberSequenceKeypoint.new(0.62, 0.81),
	NumberSequenceKeypoint.new(0.79, 0.95),
	NumberSequenceKeypoint.new(1, 1),
})

export type Screen = {
	show: () -> (),
	setWords: (words: string) -> (),
	setProgress: (share: number) -> (), -- 0 to 1
	close: () -> (), -- fades to the game; yields
	gui: ScreenGui,
	picture: Instance, -- to load before anything else
}

local LoadingScreen = {}

local function make(className: string, properties: { [string]: any }, parent: Instance?): any
	local instance = Instance.new(className) :: any
	for name, value in properties do
		instance[name] = value
	end
	instance.Parent = parent
	return instance
end

local function createText(name: string, words: string, color: Color3, parent: Instance): TextLabel
	return make("TextLabel", {
		Name = name,
		AnchorPoint = Vector2.new(0.5, 0.5),
		AutomaticSize = Enum.AutomaticSize.XY,
		BackgroundTransparency = 1,
		FontFace = FONT,
		Text = words,
		TextColor3 = color,
	}, parent)
end

local function createShape(name: string, color: Color3, isRound: boolean, parent: Instance): Frame
	local frame =
		make("Frame", { Name = name, BackgroundColor3 = color, BorderSizePixel = 0 }, parent)
	if isRound then
		make("UICorner", { CornerRadius = UDim.new(0.5, 0) }, frame)
	end
	return frame
end

local function put(object: GuiObject, at: Vector2, size: Vector2)
	object.Position = UDim2.fromOffset(at.X, at.Y)
	object.Size = UDim2.fromOffset(size.X, size.Y)
end

-- Not on the screen until `show`. `progress` is how full the bar starts.
function LoadingScreen.create(words: string, progress: number): Screen
	local gui: ScreenGui = make("ScreenGui", {
		Name = "Loading",
		DisplayOrder = ORDER,
		ResetOnSpawn = false,
		SafeAreaCompatibility = Enum.SafeAreaCompatibility.None,
		ScreenInsets = Enum.ScreenInsets.None,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
	})
	local back = createShape("Back", GREEN, false, gui)
	back.Active = true
	back.Size = UDim2.fromScale(1, 1)

	local line = make("Frame", { Name = "GoldLine", BackgroundTransparency = 1, ZIndex = 2 }, gui)
	local lineCorner = make("UICorner", {}, line)
	local lineStroke = make("UIStroke", {
		BorderStrokePosition = Enum.BorderStrokePosition.Inner,
		Color = GOLD,
	}, line)

	local canvas = make("Frame", {
		Name = "Canvas",
		AnchorPoint = Vector2.new(0.5, 0.5),
		BackgroundTransparency = 1,
		Position = UDim2.fromScale(0.5, 0.5),
	}, gui)
	local canvasScale = make("UIScale", {}, canvas)
	local glow = createShape("Glow", GLOW, false, canvas)
	make("UIGradient", {
		Transparency = GLOW_FADE,
		Type = Enum.GradientType.Elliptical,
	}, glow)
	local titleShadow = createText("TitleShadow", "BANANA HEIST", INK, canvas)
	local title = createText("Title", "BANANA HEIST", BANANA, canvas)
	local floor = createShape("Floor", INK, true, canvas)
	local monkey =
		make("ImageLabel", { Name = "Monkey", BackgroundTransparency = 1, Image = MONKEY }, canvas)
	local isClosed = false
	-- No shadow without its monkey.
	floor.Visible = false
	task.spawn(function()
		while not (monkey.IsLoaded or isClosed) do -- it has no signal for this
			task.wait()
		end
		floor.Visible = true
	end)
	local wordsText = createText("Words", words, PAPER, canvas)
	local bar = createShape("Bar", INK, true, canvas)
	make("UIStroke", { Color = GOLD, Thickness = 2 }, bar)
	local fill = createShape("Fill", BANANA, true, bar)

	local style = DESKTOP
	-- An empty bar still shows a dot at its start.
	local function getFillSize(): UDim2
		return UDim2.fromScale(math.clamp(progress, style.bar.size.Y / style.bar.size.X, 1), 1)
	end

	local function place()
		local camera = Workspace.CurrentCamera
		local screen = gui.AbsoluteSize
		if not gui.Parent then
			screen = if camera then camera.ViewportSize else DESKTOP.canvas
		end
		local desktopScale = math.min(screen.X / DESKTOP.canvas.X, screen.Y / DESKTOP.canvas.Y)
		style = if desktopScale >= SMALLEST_DESKTOP then DESKTOP else PHONE
		local scale = math.min(screen.X / style.canvas.X, screen.Y / style.canvas.Y)
		if scale <= 0 then
			return
		end

		local inset = math.round(style.line.inset * scale)
		line.Position = UDim2.fromOffset(inset, inset)
		line.Size = UDim2.new(1, -2 * inset, 1, -2 * inset)
		lineCorner.CornerRadius = UDim.new(0, style.line.radius * scale)
		lineStroke.Thickness = math.max(style.line.thickness * scale, 1)

		canvasScale.Scale = scale
		canvas.Size = UDim2.fromOffset(style.canvas.X, style.canvas.Y)
		put(glow, style.glow.center - style.glow.size / 2, style.glow.size)
		local center = style.title.center
		title.Position = UDim2.fromOffset(center.X, center.Y)
		titleShadow.Position = UDim2.fromOffset(center.X, center.Y + style.title.shadow)
		title.TextSize, titleShadow.TextSize = style.title.size, style.title.size
		put(monkey, style.monkey.at, style.monkey.size)
		put(floor, style.floor.at, style.floor.size)
		wordsText.Position = UDim2.fromOffset(style.words.center.X, style.words.center.Y)
		wordsText.TextSize = math.max(style.words.size, SMALLEST_TEXT / scale)
		put(bar, style.bar.at, style.bar.size)
		fill.Size = getFillSize()
	end
	place()

	local resized: RBXScriptConnection? = nil

	local function show()
		if isClosed or gui.Parent then
			return
		end
		resized = gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(place)
		gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
		place()
	end

	local function setProgress(share: number)
		if share > progress then
			progress = share
			TweenService:Create(fill, FILL, { Size = getFillSize() }):Play()
		end
	end

	local function close()
		if isClosed then
			return
		end
		isClosed = true
		if resized then
			resized:Disconnect()
		end
		back.Active = false
		for _, object in gui:GetDescendants() do
			local goal: { [string]: number }? = if object:IsA("Frame")
				then { BackgroundTransparency = 1 }
				elseif object:IsA("TextLabel") then { TextTransparency = 1 }
				elseif object:IsA("ImageLabel") then { ImageTransparency = 1 }
				elseif object:IsA("UIStroke") then { Transparency = 1 }
				else nil
			if goal then
				TweenService:Create(object, FADE, goal):Play()
			end
		end
		task.wait(FADE.Time)
		gui:Destroy()
	end

	local function setWords(newWords: string)
		wordsText.Text = newWords
	end

	return {
		show = show,
		setWords = setWords,
		setProgress = setProgress,
		close = close,
		gui = gui,
		picture = monkey,
	}
end

LoadingScreen.FillSeconds = FILL.Time

return LoadingScreen
