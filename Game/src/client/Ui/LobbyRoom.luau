--!strict
-- The room between heists: who is in the crew and who is ready, the room's code, the bank, and the
-- countdown. Asks the server through the remotes "SetReady" and "LeaveRoom". Reads the workspace
-- attributes "RoomCode", "RoomOpen", "RoomLeader" and "StartAt", and the player attributes "Ready" and
-- "BandanaColor".
-- There is one bank, so its cards cannot be pressed yet.
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local RoomConfig = require(ReplicatedStorage.Shared.Config.RoomConfig)
local Invite = require(script.Parent.Parent.Invite)
local Build = require(script.Parent.Build)
local Icons = require(script.Parent.Icons)
local Layout = require(script.Parent.Layout)
local LobbyButton = require(script.Parent.LobbyButton)
local LobbyLayout = require(script.Parent.LobbyLayout)
local LobbyText = require(script.Parent.LobbyText)
local MoneyChip = require(script.Parent.MoneyChip)
local Theme = require(script.Parent.Theme)
local ask = require(script.Parent.ask)

local PANEL_TRANSPARENCY = 0.05
local GREY = Color3.fromHex("#8A93A3")
local COPY_SECONDS = 4
local COUNT_SECONDS = 0.1
-- The dashed edge of an empty place: 6 long, 5 apart, along lines at 45 degrees.
local DASH_LENGTH = 11
local DASHES = NumberSequence.new({
	NumberSequenceKeypoint.new(0, 0.75),
	NumberSequenceKeypoint.new(0.545, 0.75),
	NumberSequenceKeypoint.new(0.546, 1),
	NumberSequenceKeypoint.new(1, 1),
})

type Style = {
	size: Vector2,
	padding: number,
	header: { y: number, title: number, code: number, chip: number }, -- y: the middle of the line
	lines: { y: number, text: number }, -- "Crew" and "Bank"
	columns: { y: number, bottom: number, gap: number }, -- bottom: from the panel's edge
	rows: { gap: number, name: number, state: number, inset: number },
	cards: {
		width: number,
		lockedWidth: number,
		gap: number,
		words: number,
		icon: number,
		name: number,
		state: number,
	},
	footer: { y: number, height: number, text: number, gap: number }, -- y: from the panel's bottom
	ready: { size: Vector2, text: number },
	count: { words: number, number: number },
}

local WIDE: Style = {
	size = Vector2.new(1000, 517),
	padding = 25,
	header = { y = 48, title = 26, code = 20, chip = 43 },
	lines = { y = 98, text = 14 },
	columns = { y = 118, bottom = 101, gap = 18 },
	rows = { gap = 10, name = 18, state = 15, inset = 17 },
	cards = {
		width = 202,
		lockedWidth = 200,
		gap = 12,
		words = 65,
		icon = 68,
		name = 17,
		state = 14,
	},
	footer = { y = 53, height = 46, text = 15, gap = 12 },
	ready = { size = Vector2.new(260, 56), text = 20 },
	count = { words = 17, number = 40 },
}
local COMPACT: Style = {
	size = Vector2.new(750, 328),
	padding = 13,
	header = { y = 32, title = 17, code = 16, chip = 40 },
	lines = { y = 70, text = 12 },
	columns = { y = 85, bottom = 70, gap = 10 },
	rows = { gap = 6, name = 14, state = 13, inset = 13 },
	cards = {
		width = 167,
		lockedWidth = 140,
		gap = 8,
		words = 50,
		icon = 46,
		name = 13,
		state = 12,
	},
	footer = { y = 35, height = 44, text = 13, gap = 8 },
	ready = { size = Vector2.new(200, 48), text = 17 },
	count = { words = 14, number = 30 },
}

export type Room = {
	setOn: (on: boolean) -> (),
	getFirst: () -> GuiObject?, -- for a controller
}

local LobbyRoom = {}

-- You first, then the others in the order they came.
local function getCrew(): { Player }
	local crew: { Player } = { Players.LocalPlayer }
	for _, player in Players:GetPlayers() do
		if player ~= Players.LocalPlayer then
			table.insert(crew, player)
		end
	end
	return crew
end

local function createState(words: string, tick: boolean, textSize: number): Frame
	return Build.group({ Name = "State" }, {
		Build.list(Enum.FillDirection.Horizontal, 5),
		Build.icon(Icons.Tick, textSize, Theme.Accent, { Name = "Tick", Visible = tick }),
		Build.text({
			Name = "Words",
			FontFace = if tick then Theme.ExtraBold else Theme.Bold,
			LayoutOrder = 1,
			Text = words,
			TextColor3 = if tick then Theme.Accent else Theme.TextDim,
			TextSize = Build.fontSize(textSize),
		}),
	})
end

local function createPlace(style: Style, player: Player?, size: Vector2): Frame
	local edge = Build.edge()
	local place = Build.make("Frame", {
		Name = if player then player.Name else "Empty",
		BackgroundColor3 = Theme.Slot,
		BackgroundTransparency = if player then Theme.SlotTransparency else 1,
		BorderSizePixel = 0,
		Size = UDim2.fromOffset(size.X, size.Y),
	}, { Build.corner(10), edge })
	local inset = style.rows.inset
	if not player then
		edge.Transparency = 0
		Build.make("UIGradient", {
			Rotation = 45,
			-- Measured: at 45 degrees one repeat is twice the shorter side along the edge.
			Scale = DASH_LENGTH / (2 * math.min(size.X, size.Y)),
			TileMode = Enum.GradientTileMode.Repeat,
			Transparency = DASHES,
			Parent = edge,
		})
		Build.text({
			Name = "Words",
			AnchorPoint = Vector2.new(0, 0.5),
			Position = UDim2.new(0, inset, 0.5, 0),
			Text = LobbyText.emptyPlace,
			TextColor3 = Theme.TextDim,
			TextSize = Build.fontSize(style.rows.state),
			Parent = place,
		})
		return place
	end

	local isLeader = Workspace:GetAttribute("RoomLeader") == player.UserId
	Build.group({
		Name = "Who",
		AnchorPoint = Vector2.new(0, 0.5),
		Position = UDim2.new(0, inset, 0.5, 0),
		Parent = place,
	}, {
		Build.list(Enum.FillDirection.Horizontal, 10),
		Build.dot(style.rows.name * 0.7, player:GetAttribute("BandanaColor") or Theme.TextDim),
		Build.make("TextLabel", {
			Name = "PlayerName",
			AutomaticSize = Enum.AutomaticSize.XY,
			BackgroundTransparency = 1,
			FontFace = Theme.ExtraBold,
			LayoutOrder = 1,
			Text = if player == Players.LocalPlayer then LobbyText.you else player.DisplayName,
			TextColor3 = Theme.Text,
			TextSize = Build.fontSize(style.rows.name),
			TextTruncate = Enum.TextTruncate.AtEnd,
		}, {
			Build.make("UISizeConstraint", { MaxSize = Vector2.new(size.X - 170, math.huge) }),
		}),
		Build.icon(Icons.Crown, style.rows.name, Theme.Accent, {
			Name = "Crown",
			LayoutOrder = 2,
			Visible = isLeader,
		}),
	})
	local isReady = player:GetAttribute("Ready") == true
	local state = createState(
		if isReady then LobbyText.ready else LobbyText.notReady,
		isReady,
		style.rows.state
	)
	state.AnchorPoint = Vector2.new(1, 0.5)
	state.Position = UDim2.new(1, -inset, 0.5, 0)
	state.Parent = place
	return place
end

local function createCard(style: Style, picked: boolean, size: Vector2): Frame
	local edge = Build.edge()
	Build.light(edge, if picked then Theme.Accent else nil)
	local cards = style.cards
	local state =
		createState(if picked then LobbyText.picked else LobbyText.locked, picked, cards.state)
	state.LayoutOrder = 1
	return Build.make("Frame", {
		Name = if picked then "Bank" else "NextBank",
		BackgroundColor3 = Theme.Slot,
		BackgroundTransparency = Theme.SlotTransparency,
		BorderSizePixel = 0,
		Size = UDim2.fromOffset(size.X, size.Y),
	}, {
		Build.corner(10),
		edge,
		Build.make("Frame", {
			Name = "Picture",
			BackgroundColor3 = Theme.Empty,
			BackgroundTransparency = 0.92,
			BorderSizePixel = 0,
			Size = UDim2.new(1, 0, 1, -cards.words),
		}, {
			Build.corner(10),
			Build.icon(
				if picked then Icons.Bank else Icons.Lock,
				cards.icon,
				if picked then nil else GREY,
				{ AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5) }
			),
		}),
		Build.group({
			Name = "Words",
			AnchorPoint = Vector2.new(0, 0.5),
			Position = UDim2.new(0, 12, 1, -cards.words / 2),
		}, {
			Build.list(Enum.FillDirection.Vertical, 2),
			Build.text({
				Name = "Title",
				FontFace = Theme.ExtraBold,
				Text = if picked then LobbyText.bank else LobbyText.nextBank,
				TextColor3 = if picked then Theme.Text else Theme.TextDim,
				TextSize = Build.fontSize(cards.name),
			}),
			state,
		}),
	})
end

-- The code, or that anyone can join. Pressing the button selects the code, for Ctrl+C.
local function createCode(style: Style, code: string?): Frame
	local header = style.header
	local edge = Build.edge()
	local chip = Build.panel({
		Name = "RoomCode",
		AutomaticSize = Enum.AutomaticSize.X,
		BackgroundColor3 = Theme.Slot,
		LayoutOrder = 1,
		Size = UDim2.fromOffset(0, header.chip),
	}, 9, { Build.padding(12, 0), Build.list(Enum.FillDirection.Horizontal, 9) }, edge)
	local small = Build.text({
		Name = "Words",
		Text = if code then LobbyText.roomCode else LobbyText.openRoom,
		TextColor3 = Theme.TextDim,
		TextSize = Build.fontSize(style.lines.text),
		Parent = chip,
	})
	if not code then
		return chip
	end
	local field = Build.make("TextBox", {
		Name = "Code",
		AutomaticSize = Enum.AutomaticSize.XY,
		BackgroundTransparency = 1,
		ClearTextOnFocus = false,
		FontFace = Theme.ExtraBold,
		LayoutOrder = 1,
		Selectable = false,
		Size = UDim2.new(),
		Text = code,
		TextColor3 = Theme.Text,
		TextEditable = false,
		TextSize = Build.fontSize(header.code),
		Parent = chip,
	}) :: TextBox
	-- Without a keyboard there is no way to copy.
	local copyButton = Build.button("Copy", {
		BackgroundColor3 = Theme.Empty,
		BackgroundTransparency = 0.8,
		LayoutOrder = 2,
		Size = UDim2.fromOffset(header.chip - 10, header.chip - 10),
		Visible = UserInputService.PreferredInput == Enum.PreferredInput.KeyboardAndMouse,
		Parent = chip,
	}, 7)
	Build.icon(Icons.Copy, header.code, nil, {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Parent = copyButton,
	})
	local asked = 0
	copyButton.Activated:Connect(function()
		asked += 1
		local mine = asked
		field:CaptureFocus()
		field.SelectionStart, field.CursorPosition = 1, #code + 1
		small.Text, small.TextColor3 = LobbyText.copyHint, Theme.Accent
		small.FontFace = Theme.ExtraBold
		Build.light(edge, Theme.Accent)
		edge.Thickness = 1.5
		task.wait(COPY_SECONDS)
		if asked == mine then
			small.Text, small.TextColor3 = LobbyText.roomCode, Theme.TextDim
			small.FontFace = Theme.Bold
			Build.light(edge)
		end
	end)
	return chip
end

function LobbyRoom.mount(gui: ScreenGui, openShop: () -> ()): Room
	local player = Players.LocalPlayer
	gui.Enabled = false

	local metrics: Layout.Metrics? = nil
	local isOn = false
	local canInvite = false
	local content: Frame? = nil
	local first: GuiObject? = nil
	local isQueued = false

	local function toggleReady()
		ask("SetReady", player:GetAttribute("Ready") ~= true)
	end

	-- Bottom right: how many are ready and the button, or the countdown.
	local function createFooter(style: Style, crew: { Player }, panel: Frame)
		local ready = 0
		for _, member in crew do
			ready += if member:GetAttribute("Ready") == true then 1 else 0
		end
		local right = Build.group({
			Name = "Start",
			AnchorPoint = Vector2.new(1, 0.5),
			Position = UDim2.new(1, -style.padding, 1, -style.footer.y),
			Parent = panel,
		}, { Build.list(Enum.FillDirection.Horizontal, style.footer.gap + 6) })
		local startAt = Workspace:GetAttribute("StartAt")
		if type(startAt) ~= "number" then
			Build.text({
				Name = "ReadyCount",
				Text = LobbyText.getReadyLine(ready, #crew),
				TextColor3 = Theme.TextDim,
				TextSize = Build.fontSize(style.lines.text),
				Parent = right,
			})
			local isReady = player:GetAttribute("Ready") == true
			local button = LobbyButton.create("Ready", style.ready.size, style.ready.text, {
				LayoutOrder = 1,
				Modal = true, -- frees the mouse from shift lock
				Parent = right,
			})
			if isReady then
				button.set(LobbyText.ready, "Outline", Icons.Tick)
			else
				button.set(LobbyText.readyUp, "Yellow")
			end
			button.button.Activated:Connect(toggleReady)
			first = button.button
			return
		end

		Build.text({
			Name = "Words",
			FontFace = Theme.ExtraBold,
			Text = LobbyText.startsIn,
			TextSize = Build.fontSize(style.count.words),
			Parent = right,
		})
		local number = Build.text({
			Name = "Number",
			FontFace = Theme.ExtraBold,
			LayoutOrder = 1,
			TextColor3 = Theme.Accent,
			TextSize = Build.fontSize(style.count.number),
			Parent = right,
		})
		local cancel =
			LobbyButton.create("Cancel", Vector2.new(0, style.footer.height), style.footer.text, {
				LayoutOrder = 2,
				Modal = true,
				Parent = right,
			})
		cancel.set(LobbyText.cancel, "Outline")
		cancel.button.Activated:Connect(toggleReady)
		first = cancel.button
		task.spawn(function()
			repeat
				local left = startAt - Workspace:GetServerTimeNow()
				number.Text = tostring(math.max(math.ceil(left), 1))
				task.wait(COUNT_SECONDS)
			until not number:IsDescendantOf(gui)
		end)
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
		local fit = LobbyLayout.fit(metrics, WIDE.size, COMPACT.size)
		local style = if fit.compact then COMPACT else WIDE
		local padding, footer = style.padding, style.footer
		local crew = getCrew()

		local all = Build.make("Frame", {
			Name = "Room",
			BackgroundTransparency = 1,
			Size = UDim2.fromScale(1, 1),
		})
		content = all
		local panel = Build.make("Frame", {
			Name = "Panel",
			Active = true,
			AnchorPoint = Vector2.new(0.5, 0),
			BackgroundColor3 = Theme.Panel,
			BackgroundTransparency = PANEL_TRANSPARENCY * GuiService.PreferredTransparency,
			BorderSizePixel = 0,
			Position = UDim2.new(0.5, 0, 0, fit.y),
			Size = UDim2.fromOffset(fit.size.X, fit.size.Y),
			Parent = all,
		}, { Build.corner(14), Build.edge(), Build.make("UIScale", { Scale = fit.scale }) })
		if not fit.compact then
			MoneyChip.create(40, 16, {
				AnchorPoint = Vector2.new(1, 0),
				Position = UDim2.new(1, -metrics.margin, 0, 16),
				Parent = all,
			}, fit.scale)
		end

		-- Top line.
		local header = Build.group({
			Name = "Header",
			AnchorPoint = Vector2.new(0, 0.5),
			Position = UDim2.fromOffset(padding, style.header.y),
			Parent = panel,
		}, {
			Build.list(Enum.FillDirection.Horizontal, 20),
			Build.text({
				Name = "Title",
				FontFace = Theme.ExtraBold,
				Text = LobbyText.roomTitle,
				TextSize = Build.fontSize(style.header.title),
			}),
		})
		local code = Workspace:GetAttribute("RoomCode")
		local isOpenRoom = Workspace:GetAttribute("RoomOpen") == true
		if isOpenRoom or type(code) == "string" then
			createCode(style, if isOpenRoom then nil else code).Parent = header
		end
		-- An invitation brings the code along, so there is none without one.
		if canInvite and type(code) == "string" then
			local invite =
				LobbyButton.create("Invite", Vector2.new(0, footer.height), footer.text, {
					AnchorPoint = Vector2.new(1, 0.5),
					Position = UDim2.new(1, -padding, 0, style.header.y),
					Parent = panel,
				})
			invite.set(LobbyText.invite, "Outline", Icons.Invite)
			invite.button.Activated:Connect(Invite.open)
		end

		-- The crew on the left, the bank on the right.
		local columns, cards = style.columns, style.cards
		local bankX = fit.size.X - padding - cards.width - cards.gap - cards.lockedWidth
		local height = fit.size.Y - columns.y - columns.bottom
		local places = RoomConfig.Size
		local placeHeight = math.floor((height - (places - 1) * style.rows.gap) / places)
		local placeSize = Vector2.new(bankX - columns.gap - padding, placeHeight)

		local leaderId = Workspace:GetAttribute("RoomLeader")
		local leader: string? = nil
		for _, member in crew do
			if member.UserId == leaderId then
				leader = member.DisplayName
			end
		end
		local lines = {
			{ name = "Crew", x = padding, text = LobbyText.getCrewLine(#crew, places) },
			{
				name = "Bank",
				x = bankX,
				text = LobbyText.getBankLine(leaderId == player.UserId, leader),
			},
		}
		for _, line in lines do
			Build.text({
				Name = line.name,
				AnchorPoint = Vector2.new(0, 0.5),
				Position = UDim2.fromOffset(line.x, style.lines.y),
				Text = line.text,
				TextColor3 = Theme.TextDim,
				TextSize = Build.fontSize(style.lines.text),
				Parent = panel,
			})
		end
		for index = 1, places do
			local place = createPlace(style, crew[index], placeSize)
			place.Position =
				UDim2.fromOffset(padding, columns.y + (index - 1) * (placeHeight + style.rows.gap))
			place.Parent = panel
		end
		for index = 1, 2 do
			local card = createCard(
				style,
				index == 1,
				Vector2.new(if index == 1 then cards.width else cards.lockedWidth, height)
			)
			card.Position =
				UDim2.fromOffset(bankX + (index - 1) * (cards.width + cards.gap), columns.y)
			card.Parent = panel
		end

		-- Bottom line.
		local left = Build.group({
			Name = "Leave",
			AnchorPoint = Vector2.new(0, 0.5),
			Position = UDim2.new(0, padding, 1, -footer.y),
			Parent = panel,
		}, { Build.list(Enum.FillDirection.Horizontal, footer.gap) })
		local leave = LobbyButton.create(
			"LeaveRoom",
			Vector2.new(0, footer.height),
			footer.text,
			{ Parent = left }
		)
		leave.set(LobbyText.leave, "Outline", Icons.Leave)
		leave.button.Activated:Connect(function()
			ask("LeaveRoom")
		end)
		local shop = LobbyButton.create(
			"Shop",
			Vector2.new(0, footer.height),
			footer.text,
			{ LayoutOrder = 1, Parent = left }
		)
		shop.set(LobbyText.shop, "Outline", Icons.ShopBag)
		shop.button.Activated:Connect(openShop)
		createFooter(style, crew, panel)

		all.Parent = gui
		if wasOn then
			local again = panel:FindFirstChild(wasOn, true)
			GuiService.SelectedObject = if again and again:IsA("GuiButton") then again else first
		end
	end

	-- Once, however many things changed.
	local function redraw()
		if isOn and not isQueued then
			isQueued = true
			task.defer(function()
				isQueued = false
				draw()
			end)
		end
	end
	local function watch(member: Player)
		for _, name in { "Ready", "BandanaColor" } do
			member:GetAttributeChangedSignal(name):Connect(redraw)
		end
		redraw()
	end
	for _, name in { "RoomCode", "RoomOpen", "RoomLeader", "StartAt" } do
		Workspace:GetAttributeChangedSignal(name):Connect(redraw)
	end
	Players.PlayerAdded:Connect(watch)
	Players.PlayerRemoving:Connect(function()
		task.defer(redraw) -- they are still in the list now
	end)
	for _, member in Players:GetPlayers() do
		watch(member)
	end
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(redraw)
	Layout.watch(function(newMetrics)
		metrics = newMetrics
		redraw()
	end)
	task.spawn(function()
		canInvite = Invite.isAllowed()
		redraw()
	end)

	return {
		setOn = function(on)
			if on ~= isOn then
				isOn, gui.Enabled = on, on
				draw()
			end
		end,
		getFirst = function()
			return first
		end,
	}
end

return LobbyRoom
