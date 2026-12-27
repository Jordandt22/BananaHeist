--!strict
-- "Join with a code": six boxes over one text field that you cannot see, and a button. Asks the server
-- through the remote "EnterRoom". Reads the player attributes "EnteringRoom" and "RoomProblem".
-- On a phone it is at the top, clear of the keyboard.
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local RoomConfig = require(ReplicatedStorage.Shared.Config.RoomConfig)
local Build = require(script.Parent.Build)
local Icons = require(script.Parent.Icons)
local Layout = require(script.Parent.Layout)
local LobbyButton = require(script.Parent.LobbyButton)
local LobbyLayout = require(script.Parent.LobbyLayout)
local LobbyText = require(script.Parent.LobbyText)
local Theme = require(script.Parent.Theme)
local ask = require(script.Parent.ask)

local PANEL_TRANSPARENCY = 0.05
local SCRIM_TRANSPARENCY = 0.45
local INPUT_PRIORITY = 3000 -- as the shop's: before the keys of the game
local PROBLEM_HEIGHT = 24

type Style = {
	size: Vector2,
	padding: number,
	title: { y: number, size: number }, -- y: the middle of the line
	hint: { y: number, size: number },
	close: number,
	boxes: { y: number, size: Vector2, gap: number, text: number },
	join: { height: number, text: number },
}

local WIDE: Style = {
	size = Vector2.new(460, 275),
	padding = 25,
	title = { y = 43, size = 24 },
	hint = { y = 88, size = 14 },
	close = 38,
	boxes = { y = 114, size = Vector2.new(60, 68), gap = 10, text = 30 },
	join = { height = 52, text = 20 },
}
local COMPACT: Style = {
	size = Vector2.new(380, 212),
	padding = 15,
	title = { y = 35, size = 17 },
	hint = { y = 73, size = 12 },
	close = 40,
	boxes = { y = 91, size = Vector2.new(50, 48), gap = 10, text = 24 },
	join = { height = 48, text = 17 },
}

export type JoinPanel = { open: () -> (), close: () -> () }

local JoinPanel = {}

-- `onChanged` is called when it opens (true) and closes (false).
function JoinPanel.mount(
	gui: ScreenGui,
	scrimGui: ScreenGui,
	onChanged: (isOpen: boolean) -> ()
): JoinPanel
	local player = Players.LocalPlayer
	local length = RoomConfig.CodeLength
	gui.Enabled, scrimGui.Enabled = false, false
	Build.button("Scrim", {
		AutoButtonColor = false,
		BackgroundColor3 = Theme.Panel,
		BackgroundTransparency = SCRIM_TRANSPARENCY,
		Selectable = false,
		Size = UDim2.fromScale(1, 1),
		Parent = scrimGui,
	}, 0)

	local context = Build.make("InputContext", {
		Name = "JoinContext",
		Enabled = false,
		Priority = INPUT_PRIORITY,
		Sink = true,
	})
	local closeAction = Build.make("InputAction", { Name = "CloseJoin", Parent = context })
	Build.make("InputBinding", { KeyCode = Enum.KeyCode.ButtonB, Parent = closeAction })
	context.Parent = ReplicatedStorage

	local metrics: Layout.Metrics? = nil
	local isOpen = false
	local code = ""
	local hasTried = false -- a problem from before you opened it is not about this code
	local panel: Frame? = nil
	local render: () -> () = function() end

	local function join()
		if #code == length and player:GetAttribute("EnteringRoom") ~= true then
			hasTried = true
			ask("EnterRoom", "Code", code)
		end
	end

	local function close()
		if not isOpen then
			return
		end
		isOpen = false
		gui.Enabled, scrimGui.Enabled, context.Enabled = false, false, false
		render = function() end
		if panel then
			panel:Destroy()
			panel = nil
		end
		onChanged(false)
	end

	local function draw()
		if not (isOpen and metrics) then
			return
		end
		if panel then
			panel:Destroy()
		end
		local fit = LobbyLayout.fit(metrics, WIDE.size, COMPACT.size, true)
		local style = if fit.compact then COMPACT else WIDE
		local newPanel = Build.make("Frame", {
			Name = "Join",
			Active = true,
			AnchorPoint = Vector2.new(0.5, 0),
			BackgroundColor3 = Theme.Panel,
			BackgroundTransparency = PANEL_TRANSPARENCY * GuiService.PreferredTransparency,
			BorderSizePixel = 0,
			Position = UDim2.new(0.5, 0, 0, fit.y),
			SelectionBehaviorDown = Enum.SelectionBehavior.Stop,
			SelectionBehaviorLeft = Enum.SelectionBehavior.Stop,
			SelectionBehaviorRight = Enum.SelectionBehavior.Stop,
			SelectionBehaviorUp = Enum.SelectionBehavior.Stop,
			SelectionGroup = true,
		}, {
			Build.corner(14),
			Build.edge(),
			Build.make("UIScale", { Scale = fit.scale }),
			Build.text({
				Name = "Title",
				AnchorPoint = Vector2.new(0, 0.5),
				FontFace = Theme.ExtraBold,
				Position = UDim2.fromOffset(style.padding, style.title.y),
				Text = LobbyText.joinTitle,
				TextSize = Build.fontSize(style.title.size),
			}),
			Build.text({
				Name = "Hint",
				AnchorPoint = Vector2.new(0, 0.5),
				Position = UDim2.fromOffset(style.padding, style.hint.y),
				Text = LobbyText.joinHint,
				TextColor3 = Theme.TextDim,
				TextSize = Build.fontSize(style.hint.size),
			}),
		})
		panel = newPanel
		local closeButton = Build.button("Close", {
			AnchorPoint = Vector2.new(1, 0.5),
			BackgroundColor3 = Theme.Empty,
			BackgroundTransparency = 0.75,
			Position = UDim2.new(1, -style.padding, 0, style.title.y),
			Size = UDim2.fromOffset(style.close, style.close),
			Parent = newPanel,
		}, 9)
		Build.icon(Icons.Cross, 18, nil, {
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5),
			Parent = closeButton,
		})
		closeButton.Activated:Connect(close)

		local boxStyle = style.boxes
		local boxes: { { edge: UIStroke, letter: TextLabel } } = {}
		local inside = style.size.X - 2 * style.padding
		local step = (inside - boxStyle.size.X) / (length - 1)
		for index = 1, length do
			local edge = Build.edge()
			local letter = Build.text({
				Name = "Letter",
				AnchorPoint = Vector2.new(0.5, 0.5),
				FontFace = Theme.ExtraBold,
				Position = UDim2.fromScale(0.5, 0.5),
				TextSize = Build.fontSize(boxStyle.text),
			})
			Build.make("Frame", {
				Name = `Box{index}`,
				BackgroundColor3 = Theme.Slot,
				BackgroundTransparency = Theme.SlotTransparency,
				BorderSizePixel = 0,
				Position = UDim2.fromOffset(style.padding + (index - 1) * step, boxStyle.y),
				Size = UDim2.fromOffset(boxStyle.size.X, boxStyle.size.Y),
				Parent = newPanel,
			}, { Build.corner(8), edge, letter })
			boxes[index] = { edge = edge, letter = letter }
		end
		-- The boxes only show what is typed in here.
		local field = Build.make("TextBox", {
			Name = "Code",
			BackgroundTransparency = 1,
			ClearTextOnFocus = false,
			Position = UDim2.fromOffset(style.padding, boxStyle.y),
			Size = UDim2.fromOffset(inside, boxStyle.size.Y),
			Text = code,
			TextSize = Build.fontSize(boxStyle.text),
			TextTransparency = 1,
			ZIndex = 2,
			Parent = newPanel,
		}) :: TextBox

		local problem = Build.text({
			Name = "Problem",
			AnchorPoint = Vector2.new(0, 0.5),
			FontFace = Theme.ExtraBold,
			Position = UDim2.fromOffset(
				style.padding,
				boxStyle.y + boxStyle.size.Y + 4 + PROBLEM_HEIGHT / 2
			),
			TextColor3 = Theme.Danger,
			TextSize = Build.fontSize(style.hint.size),
			Parent = newPanel,
		})
		local joinButton =
			LobbyButton.create("Join", Vector2.new(inside, style.join.height), style.join.text, {
				AnchorPoint = Vector2.new(0, 1),
				Position = UDim2.new(0, style.padding, 1, -style.padding),
				Parent = newPanel,
			})
		joinButton.button.Activated:Connect(join)

		render = function()
			local entering = player:GetAttribute("EnteringRoom") == true
			for index, box in boxes do
				box.letter.Text = code:sub(index, index)
				local isNext = index == math.min(#code + 1, length)
				Build.light(box.edge, if isNext and not entering then Theme.Accent else nil)
			end
			local words = LobbyText.getProblem(player:GetAttribute("RoomProblem"))
			local hasProblem = hasTried and not entering and words ~= nil
			problem.Visible = hasProblem
			problem.Text = words or ""
			-- The red line gets a place of its own above the button.
			newPanel.Size = UDim2.fromOffset(
				style.size.X,
				style.size.Y + if hasProblem then PROBLEM_HEIGHT else 0
			)
			field.TextEditable = not entering
			if entering then
				joinButton.set(LobbyText.joining, nil)
			else
				joinButton.set(LobbyText.join, if #code == length then "Yellow" else "Dark")
			end
		end
		field:GetPropertyChangedSignal("Text"):Connect(function()
			local clean = LobbyText.cleanCode(field.Text, length)
			if field.Text ~= clean then
				field.Text = clean -- comes back here
				return
			end
			if clean ~= code then
				code = clean
				hasTried = false
				render()
			end
		end)
		field.FocusLost:Connect(function(enterPressed)
			if enterPressed then
				join()
			end
		end)
		render()
		newPanel.Parent = gui
		if UserInputService.PreferredInput == Enum.PreferredInput.Gamepad then
			GuiService.SelectedObject = field
		else
			task.defer(field.CaptureFocus, field)
		end
	end

	closeAction.Pressed:Connect(close)
	for _, name in { "EnteringRoom", "RoomProblem" } do
		player:GetAttributeChangedSignal(name):Connect(function()
			render()
		end)
	end
	Layout.watch(function(newMetrics)
		metrics = newMetrics
		draw()
	end)

	return {
		open = function()
			if not isOpen then
				isOpen = true
				code, hasTried = "", false
				gui.Enabled, scrimGui.Enabled, context.Enabled = true, true, true
				draw()
				onChanged(true)
			end
		end,
		close = close,
	}
end

return JoinPanel
