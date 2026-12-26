--!strict
-- The top of the screen: the objective in the middle and the wanted stars on the right.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local StarConfig = require(ReplicatedStorage.Shared.Config.StarConfig)
local Build = require(script.Parent.Build)
local HeistText = require(script.Parent.HeistText)
local Icons = require(script.Parent.Icons)
local Layout = require(script.Parent.Layout)
local Motion = require(script.Parent.Motion)
local Theme = require(script.Parent.Theme)

local STAR_SIZE = 17
local GAP = 8 -- between the pieces, and to the top of the screen
local PADDING_X = 13
local STAR_OFF_TRANSPARENCY = 0.6
local PLAYER_FACTS = { "Down", "CarryingBag", "HasKeycard" }
local HEIST_FACTS =
	{ "HeistState", "EscapeAt", "BagsInVan", "VaultOpen", "KeycardPlace", "KeycardHolder" }

local TopBar = {}

local function getObjective(player: Player): string?
	if Workspace:GetAttribute("HeistState") ~= "Playing" or player:GetAttribute("Down") then
		return nil
	end
	local escapeAt = Workspace:GetAttribute("EscapeAt")
	return HeistText.getObjective({
		hasKeycard = player:GetAttribute("HasKeycard") == true,
		carryingBag = player:GetAttribute("CarryingBag") == true,
		vaultOpen = Workspace:GetAttribute("VaultOpen") ~= false,
		keycardPlace = Workspace:GetAttribute("KeycardPlace"),
		keycardHolder = Workspace:GetAttribute("KeycardHolder"),
		bagsInVan = Workspace:GetAttribute("BagsInVan") or 0,
		secondsToEscape = escapeAt and escapeAt - Workspace:GetServerTimeNow(),
	})
end

local function mountObjective(gui: ScreenGui): (Frame, UIScale, UISizeConstraint)
	local player = Players.LocalPlayer
	local widest = Instance.new("UISizeConstraint")
	local label = Build.text({
		Name = "Text",
		FontFace = Theme.ExtraBold,
		TextSize = 13,
		TextWrapped = true,
	})
	widest.Parent = label
	local scale = Instance.new("UIScale")
	local panel = Build.panel({
		Name = "Objective",
		AnchorPoint = Vector2.new(0.5, 0),
		Parent = gui,
	}, 10, { scale })
	Build.group({ Name = "Inside", Parent = panel }, { Build.padding(PADDING_X, 7), label })
	-- The yellow bar at the left. Inset by the corner, because a panel cannot clip to round corners.
	Build.make("Frame", {
		Name = "Accent",
		AnchorPoint = Vector2.new(0, 0.5),
		BackgroundColor3 = Theme.Accent,
		BorderSizePixel = 0,
		Position = UDim2.fromScale(0, 0.5),
		Size = UDim2.new(0, 3, 1, -12),
		Parent = panel,
	}, { Build.corner(2) })

	local function render()
		local objective = getObjective(player)
		panel.Visible = objective ~= nil
		if objective and label.Text ~= objective then
			label.Text = objective
		end
	end
	for _, name in PLAYER_FACTS do
		player:GetAttributeChangedSignal(name):Connect(render)
	end
	for _, name in HEIST_FACTS do
		Workspace:GetAttributeChangedSignal(name):Connect(render)
	end
	RunService.Heartbeat:Connect(function()
		if Workspace:GetAttribute("EscapeAt") then
			render() -- the countdown
		end
	end)
	render()
	return panel, scale, widest
end

-- Hidden until the first star.
local function mountStars(gui: ScreenGui): (Frame, UIScale)
	local scale = Instance.new("UIScale")
	local panel = Build.panel({
		Name = "Stars",
		AnchorPoint = Vector2.new(1, 0),
		Parent = gui,
	}, 10, { Build.padding(9, 7), Build.list(Enum.FillDirection.Horizontal, 4), scale })

	local stars: { ImageLabel } = {}
	local pops: { UIScale } = {}
	for index = 1, StarConfig.MaxStars do
		local star = Build.icon(Icons.Star, STAR_SIZE, nil, {
			Name = "Star",
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5),
		})
		local pop = Instance.new("UIScale")
		pop.Parent = star
		Build.make("Frame", {
			Name = `Slot{index}`,
			BackgroundTransparency = 1,
			LayoutOrder = index,
			Size = UDim2.fromOffset(STAR_SIZE, STAR_SIZE),
			Parent = panel,
		}, { star })
		stars[index] = star
		pops[index] = pop
	end

	local shown = 0
	local function render()
		local level = Workspace:GetAttribute("Stars") or 0
		panel.Visible = level > 0 and Workspace:GetAttribute("HeistState") ~= "Won"
		for index, star in stars do
			local on = index <= level
			star.ImageColor3 = if on then Theme.Accent else Theme.Text
			star.ImageTransparency = if on then 0 else STAR_OFF_TRANSPARENCY
			if on and index > shown then
				Motion.pop(pops[index])
			end
		end
		shown = level
	end
	Workspace:GetAttributeChangedSignal("Stars"):Connect(render)
	Workspace:GetAttributeChangedSignal("HeistState"):Connect(render)
	render()
	return panel, scale
end

function TopBar.mount(gui: ScreenGui)
	local objective, objectiveScale, widest = mountObjective(gui)
	local stars, starsScale = mountStars(gui)
	local starsWidth = StarConfig.MaxStars * (STAR_SIZE + 4) + 14

	Layout.watch(function(metrics)
		local scale = metrics.scale
		objectiveScale.Scale = scale
		starsScale.Scale = scale

		-- In the middle of Roblox's own bar, where there is one and it is tall enough.
		local height = 30 * scale
		local y = math.max((metrics.topBar - height) / 2, GAP)
		local middle = metrics.size.X / 2
		objective.Position = UDim2.fromOffset(middle, y)
		stars.Position = UDim2.fromOffset(metrics.topRight, y)

		-- Long lines wrap before they reach Roblox's buttons or the stars.
		local left = middle - metrics.topLeft - GAP
		local right = metrics.topRight - starsWidth * scale - GAP - middle
		local room = math.max(math.min(left, right) * 2 / scale - 2 * PADDING_X, 120)
		widest.MaxSize = Vector2.new(room, math.huge)
	end)
end

return TopBar
