--!strict
-- Top left: who is in the crew, who is down, and who carries a bag or the keycard.
local Players = game:GetService("Players")

local Build = require(script.Parent.Build)
local Icons = require(script.Parent.Icons)
local Layout = require(script.Parent.Layout)
local Theme = require(script.Parent.Theme)

local WIDTH = 150
local INSIDE = WIDTH - 18
local ROW_HEIGHT = 17
local ICON_SIZE = 15
local NAME_X = 15
local DOWN_WIDTH = 46
local GAP = 4
local WATCHED = { "Down", "CarryingBag", "HasKeycard", "BandanaColor" }

type Row = { frame: Frame, connections: { RBXScriptConnection } }

local CrewPanel = {}

local function createRow(player: Player): Row
	local you = player == Players.LocalPlayer
	local dot = Build.dot(9, Theme.TextDim)
	dot.AnchorPoint = Vector2.new(0, 0.5)
	dot.Position = UDim2.fromScale(0, 0.5)
	local name = Build.text({
		Name = "PlayerName",
		AutomaticSize = Enum.AutomaticSize.None,
		Position = UDim2.fromOffset(NAME_X, 0),
		Text = if you then "You" else player.DisplayName,
		TextSize = 12,
		TextTruncate = Enum.TextTruncate.AtEnd,
		TextXAlignment = Enum.TextXAlignment.Left,
	})
	local down = Build.text({
		Name = "Down",
		FontFace = Theme.ExtraBold,
		Text = "DOWN",
		TextColor3 = Theme.Danger,
		TextSize = 12,
	})
	local bag = Build.icon(Icons.Bag, ICON_SIZE, Theme.Accent, { Name = "Bag", LayoutOrder = 1 })
	local card = Build.icon(Icons.Card, ICON_SIZE, nil, { Name = "Keycard", LayoutOrder = 2 })
	local state = Build.group({
		Name = "State",
		AnchorPoint = Vector2.new(1, 0.5),
		Position = UDim2.fromScale(1, 0.5),
	}, { Build.list(Enum.FillDirection.Horizontal, GAP), down, bag, card })
	local frame = Build.make("Frame", {
		Name = player.Name,
		BackgroundTransparency = 1,
		Size = UDim2.fromOffset(INSIDE, ROW_HEIGHT),
	}, { dot, name, state })

	local function render()
		local isDown = player:GetAttribute("Down") == true
		down.Visible = isDown
		bag.Visible = not isDown and player:GetAttribute("CarryingBag") == true
		card.Visible = not isDown and player:GetAttribute("HasKeycard") == true
		name.TextColor3 = if isDown then Theme.TextDim else Theme.Text
		dot.BackgroundColor3 = player:GetAttribute("BandanaColor") or Theme.TextDim

		local taken = if isDown then DOWN_WIDTH else 0
		for _, icon in { bag, card } do
			taken += if icon.Visible then ICON_SIZE + GAP else 0
		end
		name.Size = UDim2.new(0, INSIDE - NAME_X - taken, 1, 0)
	end
	local connections = {}
	for _, attribute in WATCHED do
		table.insert(connections, player:GetAttributeChangedSignal(attribute):Connect(render))
	end
	render()
	return { frame = frame, connections = connections }
end

function CrewPanel.mount(gui: ScreenGui)
	local scale = Instance.new("UIScale")
	local panel = Build.panel({ Name = "Crew", Parent = gui }, 10, {
		Build.padding(9, 8),
		Build.list(Enum.FillDirection.Vertical, GAP),
		scale,
	})
	local rows: { [Player]: Row } = {}

	-- You first, then the others in the order they joined.
	local function sort()
		for index, player in Players:GetPlayers() do
			local row = rows[player]
			if row then
				row.frame.LayoutOrder = if player == Players.LocalPlayer then 0 else index
			end
		end
	end
	local function add(player: Player)
		if not rows[player] then
			local row = createRow(player)
			rows[player] = row
			sort()
			row.frame.Parent = panel
		end
	end
	Players.PlayerAdded:Connect(add)
	Players.PlayerRemoving:Connect(function(player)
		local row = rows[player]
		if row then
			rows[player] = nil
			for _, connection in row.connections do
				connection:Disconnect()
			end
			row.frame:Destroy()
		end
	end)
	for _, player in Players:GetPlayers() do
		add(player)
	end

	Layout.watch(function(metrics)
		scale.Scale = metrics.scale
		panel.Position = UDim2.fromOffset(metrics.margin, metrics.topBar + 2)
	end)
end

return CrewPanel
