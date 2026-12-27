--!strict
-- The shop: a tab for each slot, a card for each item, a preview on your own monkey, and one button
-- that buys, wears or takes off. What is for sale is in ShopConfig, the words are in ShopText.
-- Reads the player attributes "Money", "SaveState" and "Item_<Id>", and asks the server through the
-- remotes "BuyItem" and "WearItem". There is no answer: the attributes change.
-- Open only in the menu and while the crew gathers. Sizes and places are in ShopLayout.
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local BazookaConfig = require(ReplicatedStorage.Shared.Config.BazookaConfig)
local ShopConfig = require(ReplicatedStorage.Shared.Config.ShopConfig)
local Build = require(script.Parent.Build)
local Icons = require(script.Parent.Icons)
local Layout = require(script.Parent.Layout)
local MoneyChip = require(script.Parent.MoneyChip)
local Phase = require(script.Parent.Phase)
local ShopLayout = require(script.Parent.ShopLayout)
local ShopPreview = require(script.Parent.ShopPreview)
local ShopText = require(script.Parent.ShopText)
local Theme = require(script.Parent.Theme)

local PANEL_TRANSPARENCY = 0.05
local SCRIM_TRANSPARENCY = 0.45
local GREY = Color3.fromHex("#5A616C")
local WAIT_SECONDS = 2 -- for the server, before you can press again
local CHANGED_SECONDS = 0.4 -- so a double press on Buy does not also take it off
local INPUT_PRIORITY = 3000 -- before the movement keys: the button that closes also crouches

type Card = {
	item: ShopConfig.Item,
	frame: TextButton,
	edge: UIStroke,
	price: TextLabel,
	tick: ImageLabel,
}

-- `onClosed` is called when it closes, however that happens.
export type Shop = { open: (onClosed: (() -> ())?) -> (), close: () -> () }

local Shop = {}

local function getFacts(slot: ShopConfig.Slot, item: ShopConfig.Item): ShopText.Facts
	local player = Players.LocalPlayer
	local state, money = player:GetAttribute("Item_" .. item.Id), player:GetAttribute("Money")
	return {
		state = if type(state) == "string" then state else nil,
		price = item.Price,
		money = if type(money) == "number" then money else nil,
		worn = slot.Worn,
		off = player:GetAttribute("SaveState") == "Off",
		shots = if item.Id == "BananaBazooka" then BazookaConfig.Rockets else nil,
	}
end

-- What you wear in this slot, else the first.
local function getFirstPick(slot: ShopConfig.Slot): ShopConfig.Item
	for _, item in slot.Items do
		if Players.LocalPlayer:GetAttribute("Item_" .. item.Id) == "Worn" then
			return item
		end
	end
	return slot.Items[1]
end

local function createCard(
	style: ShopLayout.Style,
	slot: ShopConfig.Slot,
	item: ShopConfig.Item
): Card
	local inset = style.cardText.inset
	local edge = Build.edge()
	local price = Build.text({
		Name = "Price",
		FontFace = Theme.ExtraBold,
		LayoutOrder = 1,
		TextSize = Build.fontSize(style.cardText.price),
	})
	local tick = Build.icon(Icons.Tick, style.cardText.price, Theme.Accent, { Name = "Tick" })
	local frame = Build.button(item.Id, { ClipsDescendants = true }, 10)
	edge.Parent = frame
	Build.make("Frame", {
		Name = "Picture",
		BackgroundColor3 = Theme.Empty,
		BackgroundTransparency = 0.92,
		BorderSizePixel = 0,
		Size = UDim2.new(1, 0, 0, style.cards.picture),
		Parent = frame,
	}, {
		Build.corner(10),
		Build.icon(Icons.getShop(slot.Id, item.Id), style.cards.icon, nil, {
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5),
		}),
	})
	Build.make("Frame", {
		Name = "Words",
		BackgroundTransparency = 1,
		Position = UDim2.fromOffset(inset, style.cards.picture),
		Size = UDim2.new(1, -2 * inset, 1, -style.cards.picture),
		Parent = frame,
	}, {
		Build.make("UIListLayout", {
			SortOrder = Enum.SortOrder.LayoutOrder,
			VerticalAlignment = Enum.VerticalAlignment.Center,
		}),
		Build.text({
			Name = "Title",
			AutomaticSize = Enum.AutomaticSize.Y,
			FontFace = Theme.ExtraBold,
			LineHeight = 0.9, -- two lines and the price just fit a phone's card
			Size = UDim2.fromScale(1, 0),
			Text = item.Name,
			TextSize = Build.fontSize(style.cardText.name),
			TextWrapped = true,
			TextXAlignment = Enum.TextXAlignment.Left,
		}),
		Build.group(
			{ Name = "State", LayoutOrder = 1 },
			{ Build.list(Enum.FillDirection.Horizontal, 5), tick, price }
		),
	})
	return { item = item, frame = frame, edge = edge, price = price, tick = tick }
end

-- `gui` is inside the notches, `scrimGui` covers everything. Returns the ways to open and close it.
function Shop.mount(gui: ScreenGui, scrimGui: ScreenGui): Shop
	local player = Players.LocalPlayer
	gui.Enabled, scrimGui.Enabled = false, false
	-- A button, so that nothing behind the shop can be pressed.
	Build.make("TextButton", {
		Name = "Scrim",
		AutoButtonColor = false,
		BackgroundColor3 = Theme.Panel,
		BackgroundTransparency = SCRIM_TRANSPARENCY,
		BorderSizePixel = 0,
		Selectable = false,
		Size = UDim2.fromScale(1, 1),
		Text = "",
		Parent = scrimGui,
	})

	local context = Instance.new("InputContext")
	context.Name = "ShopContext"
	context.Priority = INPUT_PRIORITY
	context.Sink = true
	context.Enabled = false
	local closeAction = Build.make("InputAction", { Name = "CloseShop", Parent = context })
	Build.make("InputBinding", { KeyCode = Enum.KeyCode.ButtonB, Parent = closeAction })
	context.Parent = ReplicatedStorage

	local slot = ShopConfig.Slots[1]
	local picked = slot.Items[1]
	local metrics: Layout.Metrics? = nil
	local isOpen = false
	local whenClosed: (() -> ())? = nil
	local canPressAt = 0
	-- What is drawn now; replaced whenever the screen changes.
	local refresh: () -> () = function() end
	local panel: Frame? = nil

	local function press()
		local button = ShopText.getButton(getFacts(slot, picked))
		if not (button and button.action) or os.clock() < canPressAt then
			return
		end
		local buying = button.action == "Buy"
		local remote = ReplicatedStorage:FindFirstChild(if buying then "BuyItem" else "WearItem")
		if remote and remote:IsA("RemoteEvent") then
			canPressAt = os.clock() + WAIT_SECONDS
			if buying then
				remote:FireServer(picked.Id)
			else
				remote:FireServer(picked.Id, button.action == "Wear")
			end
			refresh()
			task.delay(WAIT_SECONDS, function()
				refresh()
			end)
		end
	end

	local function close()
		if not isOpen then
			return
		end
		isOpen = false
		gui.Enabled, scrimGui.Enabled, context.Enabled = false, false, false
		if GuiService.SelectedObject and GuiService.SelectedObject:IsDescendantOf(gui) then
			GuiService.SelectedObject = nil
		end
		if panel then
			panel:Destroy()
			panel = nil
		end
		refresh = function() end
		if whenClosed then
			whenClosed()
		end
	end

	local function draw()
		if not (isOpen and metrics) then
			return
		end
		if panel then
			panel:Destroy()
		end

		local fit = ShopLayout.fit(metrics, #ShopConfig.Slots)
		local style, size = fit.style, fit.size
		local newPanel = Build.make("Frame", {
			Name = "Shop",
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
			Size = UDim2.fromOffset(size.X, size.Y),
		}, {
			Build.corner(14),
			Build.edge(),
			Build.make("UIScale", { Scale = fit.scale }),
			Build.text({
				Name = "Title",
				AnchorPoint = Vector2.new(0, 0.5),
				FontFace = Theme.ExtraBold,
				Position = UDim2.fromOffset(style.padding, style.title.y),
				Text = ShopText.title,
				TextSize = Build.fontSize(style.title.size),
			}),
			MoneyChip.create(style.chip.height, style.chip.text, {
				AnchorPoint = Vector2.new(1, 0.5),
				Position = UDim2.new(
					1,
					-style.padding - style.close - ShopLayout.ChipGap,
					0,
					style.header
				),
			}),
		})
		panel = newPanel

		local closeButton = Build.button("Close", {
			AnchorPoint = Vector2.new(1, 0.5),
			BackgroundColor3 = Theme.Empty,
			BackgroundTransparency = 0.75,
			Modal = true, -- frees the mouse from shift lock
			Position = UDim2.new(1, -style.padding, 0, style.header),
			Size = UDim2.fromOffset(style.close, style.close),
			Parent = newPanel,
		}, 9)
		Build.icon(Icons.Cross, 18, nil, {
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5),
			Parent = closeButton,
		})
		closeButton.Activated:Connect(close)

		local line = Build.text({
			Name = "Line",
			AnchorPoint = Vector2.new(0, 0.5),
			Position = UDim2.fromOffset(style.padding, style.line),
			TextColor3 = Theme.TextDim,
			TextSize = Build.fontSize(style.small),
			Parent = newPanel,
		})
		local list = Build.make("ScrollingFrame", {
			Name = "Items",
			AutomaticCanvasSize = Enum.AutomaticSize.Y,
			BackgroundTransparency = 1,
			BorderSizePixel = 0,
			CanvasSize = UDim2.new(),
			Position = UDim2.fromOffset(style.padding, style.cards.y),
			ScrollBarImageColor3 = Theme.TextDim,
			ScrollBarThickness = 4,
			ScrollingDirection = Enum.ScrollingDirection.Y,
			Selectable = false,
			Size = UDim2.fromOffset(fit.cardsWidth, size.Y - style.cards.y - style.padding),
			Parent = newPanel,
		})
		local preview = ShopPreview.create(
			Vector2.new(fit.previewWidth, size.Y - style.preview.y - style.previewBottom),
			{
				Position = UDim2.fromOffset(fit.previewX, style.preview.y),
				Parent = newPanel,
			}
		)
		local function createWords(name: string, bottom: number, properties: Build.Properties)
			properties.Name = name
			properties.AnchorPoint = Vector2.new(0, 0.5)
			properties.AutomaticSize = Enum.AutomaticSize.Y
			properties.Position = UDim2.new(0, fit.wordsX, 1, -bottom)
			properties.Size = UDim2.fromOffset(style.words.width, 0)
			properties.TextWrapped = true
			properties.TextXAlignment = Enum.TextXAlignment.Left
			properties.Parent = newPanel
			return Build.text(properties)
		end
		local itemName = createWords("ItemName", style.nameBottom, {
			FontFace = Theme.ExtraBold,
			TextSize = Build.fontSize(style.name),
		})
		local slotName = createWords("SlotName", style.slotBottom, {
			TextColor3 = Theme.TextDim,
			TextSize = Build.fontSize(style.small),
		})
		local left = createWords("MoneyLeft", style.leftBottom, {
			TextColor3 = Theme.TextDim,
			TextSize = Build.fontSize(style.small),
		})
		local buttonEdge = Build.edge()
		local buttonText = Build.text({
			AnchorPoint = Vector2.new(0.5, 0.5),
			FontFace = Theme.ExtraBold,
			Position = UDim2.fromScale(0.5, 0.5),
			TextSize = Build.fontSize(style.button.text),
		})
		local button = Build.button("Buy", {
			AnchorPoint = Vector2.new(0, 1),
			Position = UDim2.new(0, fit.wordsX, 1, -style.button.bottom),
			Size = UDim2.fromOffset(style.words.width, style.button.height),
			Parent = newPanel,
		}, 10)
		buttonEdge.Parent = button
		buttonText.Parent = button
		button.Activated:Connect(press)

		local cards: { Card } = {}
		local tabs: { [ShopConfig.Slot]: { edge: UIStroke, text: TextLabel? } } = {}

		local function render()
			for each, tab in tabs do
				local here = each == slot
				Build.light(tab.edge, if here then Theme.Accent else nil)
				if tab.text then
					tab.text.TextColor3 = if here then Theme.Text else Theme.TextDim
				end
			end
			for _, card in cards do
				local words, look = ShopText.getCard(getFacts(slot, card.item))
				Build.light(card.edge, if card.item == picked then Theme.Accent else nil)
				card.tick.Visible = look == "Worn"
				card.price.Text = words
				card.price.TextColor3 = if look == "Worn"
					then Theme.Accent
					elseif look == "Dim" then Theme.TextDim
					else Theme.Text
			end
			local facts = getFacts(slot, picked)
			itemName.Text = picked.Name
			slotName.Text = slot.Name
			left.Text = ShopText.getLine(facts)
			local found = ShopText.getButton(facts)
			button.Visible = found ~= nil
			if found then
				local yellow = found.look == "Yellow"
				local waiting = found.action ~= nil and os.clock() < canPressAt
				button.BackgroundColor3 = if yellow
					then Theme.Accent
					elseif found.look == "Grey" then GREY
					else Theme.Slot
				button.BackgroundTransparency = if waiting then 0.5 else 0
				buttonEdge.Thickness = if found.look == "Dark" then 2 else 1
				buttonEdge.Transparency = if found.look == "Dark" then 0.6 else 1
				buttonText.Text = found.text
				buttonText.TextColor3 = if yellow
					then Theme.Panel
					elseif found.look == "Grey" then Theme.TextDim
					else Theme.Text
			end
		end
		refresh = render

		local function pick(item: ShopConfig.Item)
			picked = item
			render()
			preview.show(slot, item)
		end

		local function fillCards()
			for _, card in cards do
				card.frame:Destroy()
			end
			cards = {}
			line.Text = ShopText.getSlotLine(slot.Worn, if style.compact then slot.Name else nil)
			for index, item in slot.Items do
				local card = createCard(style, slot, item)
				local column, row =
					(index - 1) % ShopLayout.CardsInRow, (index - 1) // ShopLayout.CardsInRow
				card.frame.Position = UDim2.fromOffset(
					column * (fit.cardWidth + style.cards.gap),
					row * (style.cards.size.Y + style.cards.gap)
				)
				card.frame.Size = UDim2.fromOffset(fit.cardWidth, style.cards.size.Y)
				card.frame.Activated:Connect(function()
					pick(item)
				end)
				card.frame.Parent = list
				table.insert(cards, card)
			end
		end

		local tabRow = Build.group({
			Name = "Tabs",
			Position = UDim2.fromOffset(fit.tabsX, style.tabs.y),
			Parent = newPanel,
		}, { Build.list(Enum.FillDirection.Horizontal, style.tabs.gap) })
		for index, each in ShopConfig.Slots do
			local edge = Build.edge()
			local width = style.tabs.width
			local middle = if width then 0.5 else 0 -- a tab with words is as wide as they are
			local text = if width
				then nil
				else Build.text({
					FontFace = Theme.ExtraBold,
					LayoutOrder = 1,
					Text = each.Name,
					TextSize = Build.fontSize(14),
				})
			local content = Build.group({
				Name = "Content",
				AnchorPoint = Vector2.new(middle, 0.5),
				Position = UDim2.fromScale(middle, 0.5),
			}, {
				Build.list(Enum.FillDirection.Horizontal, 8),
				Build.icon(Icons.getShop(each.Id), 20),
				text :: any,
			})
			local tab = Build.button(each.Id, {
				AutomaticSize = if width then Enum.AutomaticSize.None else Enum.AutomaticSize.X,
				LayoutOrder = index,
				Size = UDim2.fromOffset(width or 0, style.tabs.height),
				Parent = tabRow,
			}, 9)
			if not width then
				Build.padding(14, 0).Parent = tab
			end
			edge.Parent = tab
			content.Parent = tab
			tabs[each] = { edge = edge, text = text }
			tab.Activated:Connect(function()
				if slot ~= each then
					slot = each
					fillCards()
					pick(getFirstPick(each))
				end
			end)
		end

		fillCards()
		newPanel.Parent = gui
		pick(picked)
		if UserInputService.PreferredInput == Enum.PreferredInput.Gamepad then
			for _, card in cards do
				if card.item == picked then
					GuiService.SelectedObject = card.frame
				end
			end
		end
	end

	local function open(onClosed: (() -> ())?)
		if isOpen or not Phase.canShop() then
			return
		end
		isOpen = true
		whenClosed = onClosed
		picked = getFirstPick(slot)
		gui.Enabled, scrimGui.Enabled, context.Enabled = true, true, true
		draw()
	end

	-- The server has answered, or the money or the save changed.
	local function onChange()
		if isOpen then
			if os.clock() < canPressAt then
				canPressAt = os.clock() + CHANGED_SECONDS
				task.delay(CHANGED_SECONDS, function()
					refresh()
				end)
			end
			refresh()
		end
	end
	for _, name in { "Money", "SaveState" } do
		player:GetAttributeChangedSignal(name):Connect(onChange)
	end
	for _, each in ShopConfig.Slots do
		for _, item in each.Items do
			player:GetAttributeChangedSignal("Item_" .. item.Id):Connect(onChange)
		end
	end
	closeAction.Pressed:Connect(close)
	Workspace:GetAttributeChangedSignal("HeistState"):Connect(function()
		if not Phase.canShop() then
			close()
		end
	end)
	Layout.watch(function(newMetrics)
		metrics = newMetrics
		draw()
	end)
	return { open = open, close = close }
end

return Shop
