--!strict
-- The menu: Play, Private room, Join with a code and Shop, over a view of the street.
-- Asks the server through the remote "EnterRoom". Reads the player attributes "EnteringRoom" (it is
-- trying) and "RoomProblem" (why it did not work).
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")

local Build = require(script.Parent.Build)
local Icons = require(script.Parent.Icons)
local Layout = require(script.Parent.Layout)
local LobbyText = require(script.Parent.LobbyText)
local MoneyChip = require(script.Parent.MoneyChip)
local Theme = require(script.Parent.Theme)
local ask = require(script.Parent.ask)

local TITLE_FONT = Font.fromEnum(Enum.Font.FredokaOne)
local TITLE_SHADOW = Color3.fromHex("#2B1D14")
local WAITING_TRANSPARENCY = 0.5

type RowStyle = {
	height: number,
	icon: number,
	iconX: number,
	textX: number,
	text: number,
	hint: number,
}
type Style = {
	x: number, -- from the edge that is free of notches
	title: { y: number, size: number }, -- size: 1.2 times the drawn 52 and 30, this font's line height
	menu: { y: number, width: number, gap: number },
	play: RowStyle,
	rows: RowStyle,
	shop: RowStyle,
	chip: { y: number, height: number, text: number },
}

local WIDE: Style = {
	x = 72,
	title = { y = 92, size = 62 },
	menu = { y = 172, width = 380, gap = 10 },
	play = { height = 76, icon = 24, iconX = 33, textX = 58, text = 26, hint = 13 },
	rows = { height = 62, icon = 22, iconX = 30, textX = 53, text = 18, hint = 13 },
	shop = { height = 52, icon = 20, iconX = 27, textX = 45, text = 16, hint = 13 },
	chip = { y = 16, height = 40, text = 16 },
}
local COMPACT: Style = {
	x = 0,
	title = { y = 50, size = 36 },
	menu = { y = 96, width = 300, gap = 8 },
	play = { height = 58, icon = 20, iconX = 27, textX = 50, text = 20, hint = 12 },
	rows = { height = 48, icon = 20, iconX = 25, textX = 47, text = 15, hint = 12 },
	shop = { height = 44, icon = 18, iconX = 22, textX = 39, text = 14, hint = 12 },
	chip = { y = 10, height = 35, text = 14 },
}
local WIDE_FROM = 560 -- the height of the screen

type Row = {
	button: TextButton,
	words: TextLabel,
	icon: ImageLabel,
	hint: TextLabel?,
	hintText: string?,
}
export type Actions = { join: () -> (), shop: () -> () }
export type Home = {
	setOn: (on: boolean) -> (),
	getFirst: () -> GuiObject?, -- for a controller
	setProblemOn: (on: boolean) -> (), -- off while the join panel shows it
}

local LobbyHome = {}

local function createRow(
	name: string,
	style: RowStyle,
	yellow: boolean,
	source: Icons.Icon,
	words: string,
	hint: string?
): Row
	local color = if yellow then Theme.Panel else Theme.Text
	local button = Build.button(name, {
		BackgroundColor3 = if yellow then Theme.Accent else Theme.Panel,
		BackgroundTransparency = if yellow then 0 else Theme.PanelTransparency,
		Size = UDim2.new(1, 0, 0, style.height),
	}, 12)
	if not yellow then
		Build.edge().Parent = button
	end
	local icon = Build.icon(source, style.icon, color, {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.new(0, style.iconX, 0.5, 0),
		Parent = button,
	})
	local title = Build.text({
		Name = "Words",
		FontFace = Theme.ExtraBold,
		Text = words,
		TextColor3 = color,
		TextSize = Build.fontSize(style.text),
	})
	local small = if hint
		then Build.text({
			Name = "Hint",
			LayoutOrder = 1,
			Text = hint,
			TextColor3 = if yellow then Theme.Panel else Theme.TextDim,
			TextSize = Build.fontSize(style.hint),
		})
		else nil
	Build.group({
		Name = "Text",
		AnchorPoint = Vector2.new(0, 0.5),
		Position = UDim2.new(0, style.textX, 0.5, 0),
		Parent = button,
	}, { Build.list(Enum.FillDirection.Vertical, 1), title, small :: any })
	return { button = button, words = title, icon = icon, hint = small, hintText = hint }
end

function LobbyHome.mount(gui: ScreenGui, actions: Actions): Home
	local player = Players.LocalPlayer
	gui.Enabled = false

	local metrics: Layout.Metrics? = nil
	local isOn, isProblemOn = false, true
	local pressed: LobbyText.Entering? = nil
	local content: Frame? = nil
	local first: GuiObject? = nil
	local render: () -> () = function() end

	local function enter(how: LobbyText.Entering)
		if player:GetAttribute("EnteringRoom") ~= true then
			pressed = how
			ask("EnterRoom", how)
			render()
		end
	end

	local function draw()
		-- The controller stays on the button it was on.
		local selected = GuiService.SelectedObject
		local wasOn = if selected
				and content
				and selected:IsDescendantOf(content)
			then selected.Name
			else nil
		if content then
			content:Destroy()
			content = nil
		end
		if not (isOn and metrics) then
			return
		end
		local isWide = metrics.size.Y >= WIDE_FROM
		local style = if isWide then WIDE else COMPACT
		local scale = if isWide
			then math.clamp(metrics.size.Y / 720, 0.92, 2.2)
			else math.max(metrics.size.Y / 390, 1)
		local left = if isWide then style.x * scale else metrics.margin
		-- Lower where Roblox's own buttons would touch the title.
		local down = math.max(metrics.topBar - style.title.y * scale, 0)

		local all = Build.make("Frame", {
			Name = "Home",
			BackgroundTransparency = 1,
			Size = UDim2.fromScale(1, 1),
			Parent = gui,
		})
		content = all
		local titles = Build.make("Frame", {
			Name = "Title",
			BackgroundTransparency = 1,
			Position = UDim2.fromOffset(left, style.title.y * scale + down),
			Parent = all,
		}, { Build.make("UIScale", { Scale = scale }) })
		for index, color in { TITLE_SHADOW, Theme.Accent } do
			Build.text({
				Name = if index == 1 then "Shadow" else "Words",
				FontFace = TITLE_FONT,
				Position = UDim2.fromOffset(0, if index == 1 then style.title.size / 17 else 0),
				Text = LobbyText.title,
				TextColor3 = color,
				TextSize = style.title.size,
				ZIndex = index,
				Parent = titles,
			})
		end

		local play =
			createRow("Play", style.play, true, Icons.Play, LobbyText.play, LobbyText.playHint)
		local private = createRow(
			"PrivateRoom",
			style.rows,
			false,
			Icons.Lock,
			LobbyText.private,
			LobbyText.privateHint
		)
		local code = createRow(
			"JoinWithCode",
			style.rows,
			false,
			Icons.Code,
			LobbyText.code,
			LobbyText.codeHint
		)
		local shop = createRow("Shop", style.shop, false, Icons.ShopBag, LobbyText.shop)
		first = play.button
		play.button.Activated:Connect(function()
			enter("Play")
		end)
		private.button.Activated:Connect(function()
			enter("Private")
		end)
		code.button.Activated:Connect(function()
			if player:GetAttribute("EnteringRoom") ~= true then
				actions.join()
			end
		end)
		shop.button.Activated:Connect(function()
			if player:GetAttribute("EnteringRoom") ~= true then
				actions.shop()
			end
		end)
		local problem = Build.text({
			Name = "Problem",
			FontFace = Theme.ExtraBold,
			LayoutOrder = 5,
			TextColor3 = Theme.Danger,
			TextSize = Build.fontSize(if isWide then 14 else 12), -- as in the join panel
		})
		Build.textShadow().Parent = problem
		local menu = Build.make("Frame", {
			Name = "Menu",
			AutomaticSize = Enum.AutomaticSize.Y,
			BackgroundTransparency = 1,
			Position = UDim2.fromOffset(left, style.menu.y * scale + down),
			Size = UDim2.fromOffset(style.menu.width, 0),
			Parent = all,
		}, {
			Build.list(Enum.FillDirection.Vertical, style.menu.gap),
			Build.make("UIScale", { Scale = scale }),
			problem,
		})
		local rows = { play, private, code, shop }
		for index, row in rows do
			row.button.LayoutOrder = index
			row.button.Parent = menu
		end
		MoneyChip.create(style.chip.height, style.chip.text, {
			AnchorPoint = Vector2.new(1, 0),
			Position = UDim2.new(1, -metrics.margin, 0, style.chip.y),
			Parent = all,
		}, scale)

		render = function()
			local entering = player:GetAttribute("EnteringRoom") == true
			for _, row in rows do
				local faded = if entering then WAITING_TRANSPARENCY else 0
				row.button.AutoButtonColor = not entering
				row.words.TextTransparency, row.icon.ImageTransparency = faded, faded
				if row.hint and row.hintText then
					row.hint.Text = row.hintText
					row.hint.TextTransparency = faded
				end
			end
			local mine = if pressed == "Play"
				then play
				elseif pressed == "Private" then private
				else nil
			if entering and mine and mine.hint then
				mine.words.TextTransparency, mine.icon.ImageTransparency = 0, 0
				mine.hint.Text = LobbyText.Entering[pressed :: string]
				mine.hint.TextTransparency = 0
			end
			local words = LobbyText.getProblem(player:GetAttribute("RoomProblem"))
			problem.Visible = isProblemOn and not entering and words ~= nil
			problem.Text = words or ""
		end
		render()
		if wasOn then
			local again = menu:FindFirstChild(wasOn)
			GuiService.SelectedObject = if again and again:IsA("GuiButton") then again else first
		end
	end

	player:GetAttributeChangedSignal("EnteringRoom"):Connect(function()
		if player:GetAttribute("EnteringRoom") ~= true then
			pressed = nil
		end
		render()
	end)
	player:GetAttributeChangedSignal("RoomProblem"):Connect(function()
		render()
	end)
	Layout.watch(function(newMetrics)
		metrics = newMetrics
		draw()
	end)

	return {
		setOn = function(on)
			if on ~= isOn then
				isOn, gui.Enabled = on, on
				render = function() end
				draw()
			end
		end,
		getFirst = function()
			return first
		end,
		setProblemOn = function(on)
			isProblemOn = on
			render()
		end,
	}
end

return LobbyHome
