--!strict
-- Top left: who is in the crew, their health, who is down, and who carries a bag or the keycard. Before
-- the heist: who is ready.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local HealthConfig = require(ReplicatedStorage.Shared.Config.HealthConfig)
local Build = require(script.Parent.Build)
local HeistText = require(script.Parent.HeistText)
local Icons = require(script.Parent.Icons)
local Layout = require(script.Parent.Layout)
local Phase = require(script.Parent.Phase)
local Theme = require(script.Parent.Theme)

local WIDTH = 150
local INSIDE = WIDTH - 18
local NAME_HEIGHT = 17
local LINE_HEIGHT = 3
local ROW_HEIGHT = NAME_HEIGHT + 2 + LINE_HEIGHT
local ROW_GAP = 5
local ICON_SIZE = 15
local NAME_X = 15
local DOWN_WIDTH = 46
local NOT_READY_WIDTH = 58
local TICK_SIZE = 12
local GAP = 4
local WATCHED = { "Down", "CarryingBag", "HasKeycard", "BandanaColor", "Health", "Ready" }

type Row = { frame: Frame, connections: { RBXScriptConnection } }

local CrewPanel = {}

local function createRow(player: Player): Row
	local you = player == Players.LocalPlayer
	local dot = Build.dot(9, Theme.TextDim)
	dot.AnchorPoint = Vector2.new(0, 0.5)
	dot.Position = UDim2.fromOffset(0, NAME_HEIGHT / 2)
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
	local tick =
		Build.icon(Icons.Tick, TICK_SIZE, Theme.Accent, { Name = "Ready", LayoutOrder = 3 })
	local notReady = Build.text({
		Name = "NotReady",
		Text = HeistText.Lobby.notReady,
		TextColor3 = Theme.TextDim,
		TextSize = 12,
	})
	local state = Build.group({
		Name = "State",
		AnchorPoint = Vector2.new(1, 0.5),
		Position = UDim2.new(1, 0, 0, NAME_HEIGHT / 2),
	}, { Build.list(Enum.FillDirection.Horizontal, GAP), down, bag, card, tick, notReady })
	local fill = Build.make("Frame", {
		Name = "Fill",
		BackgroundColor3 = Theme.Health,
		BorderSizePixel = 0,
	}, { Build.corner(2) })
	local line = Build.make("Frame", {
		Name = "Health",
		AnchorPoint = Vector2.new(0, 1),
		BackgroundColor3 = Theme.Empty,
		BackgroundTransparency = Theme.EmptyTransparency,
		BorderSizePixel = 0,
		Position = UDim2.fromScale(0, 1),
		Size = UDim2.new(1, 0, 0, LINE_HEIGHT),
	}, { Build.corner(2), fill })
	local frame = Build.make("Frame", {
		Name = player.Name,
		BackgroundTransparency = 1,
		Size = UDim2.fromOffset(INSIDE, ROW_HEIGHT),
	}, { dot, name, state, line })

	local function render()
		local isDown = player:GetAttribute("Down") == true
		down.Visible = isDown
		bag.Visible = not isDown and player:GetAttribute("CarryingBag") == true
		card.Visible = not isDown and player:GetAttribute("HasKeycard") == true
		local gathering, isReady = Phase.isGathering(), player:GetAttribute("Ready") == true
		tick.Visible = gathering and isReady
		notReady.Visible = gathering and not isReady
		name.TextColor3 = if isDown then Theme.TextDim else Theme.Text
		dot.BackgroundColor3 = player:GetAttribute("BandanaColor") or Theme.TextDim

		local health = player:GetAttribute("Health") or HealthConfig.PlayerHealth
		fill.Size = UDim2.fromScale(math.clamp(health / HealthConfig.PlayerHealth, 0, 1), 1)

		local taken = if isDown then DOWN_WIDTH else 0
		for _, icon in { bag, card, tick } do
			taken += if icon.Visible then ICON_SIZE + GAP else 0
		end
		taken += if notReady.Visible then NOT_READY_WIDTH else 0
		name.Size = UDim2.fromOffset(INSIDE - NAME_X - taken, NAME_HEIGHT)
	end
	local connections = {}
	for _, attribute in WATCHED do
		table.insert(connections, player:GetAttributeChangedSignal(attribute):Connect(render))
	end
	table.insert(connections, Workspace:GetAttributeChangedSignal("HeistState"):Connect(render))
	render()
	return { frame = frame, connections = connections }
end

function CrewPanel.mount(gui: ScreenGui)
	local scale = Instance.new("UIScale")
	local panel = Build.panel({ Name = "Crew", Parent = gui }, 10, {
		Build.padding(9, 8),
		Build.list(Enum.FillDirection.Vertical, ROW_GAP),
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

	-- The win panel would leave its edge showing.
	local function render()
		panel.Visible = Workspace:GetAttribute("HeistState") ~= "Won"
	end
	Workspace:GetAttributeChangedSignal("HeistState"):Connect(render)
	render()
	Layout.watch(function(metrics)
		scale.Scale = metrics.scale
		panel.Position = UDim2.fromOffset(metrics.margin, metrics.topBar + 2)
	end)
end

return CrewPanel
