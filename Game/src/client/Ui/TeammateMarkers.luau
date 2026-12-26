--!strict
-- A tag over a teammate who is down, seen through walls, so the crew can find them. It is drawn on
-- the screen, not as a BillboardGui: those do not draw in a playtest with AlwaysOnTop.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Build = require(script.Parent.Build)
local Layout = require(script.Parent.Layout)
local Theme = require(script.Parent.Theme)

local HEIGHT = 2.5 -- studs above the body, which lies flat

type Marker = { frame: Frame, root: BasePart, scale: UIScale }

local TeammateMarkers = {}

local markers: { [Player]: Marker } = {}
local currentScale = 1

local function remove(player: Player)
	local marker = markers[player]
	if marker then
		markers[player] = nil
		marker.frame:Destroy()
	end
end

local function add(gui: ScreenGui, player: Player, root: BasePart)
	local scale = Build.make("UIScale", { Scale = currentScale })
	local tag = Build.panel({ Name = "Tag" }, 8, {
		Build.padding(7, 3),
		Build.list(Enum.FillDirection.Horizontal, 5),
		Build.dot(9, player:GetAttribute("BandanaColor") or Theme.TextDim),
		Build.text({ LayoutOrder = 1, Text = player.DisplayName, TextSize = 12 }),
		Build.text({
			LayoutOrder = 2,
			FontFace = Theme.ExtraBold,
			Text = "DOWN",
			TextColor3 = Theme.Danger,
			TextSize = 12,
		}),
	})
	tag.AnchorPoint = Vector2.new(0.5, 1)
	tag.Position = UDim2.new(0.5, 0, 1, -7)
	-- The pointer under the tag.
	local pointer = Build.make("Frame", {
		Name = "Pointer",
		AnchorPoint = Vector2.new(0.5, 1),
		BackgroundTransparency = 1,
		ClipsDescendants = true,
		Position = UDim2.fromScale(0.5, 1),
		Size = UDim2.fromOffset(12, 7),
	}, {
		Build.make("TextLabel", {
			AnchorPoint = Vector2.new(0.5, 0.5),
			BackgroundTransparency = 1,
			Position = UDim2.fromScale(0.5, 0.4),
			Size = UDim2.fromOffset(16, 16),
			Text = "▼",
			TextColor3 = Theme.Panel,
			TextSize = 14,
			TextTransparency = Theme.PanelTransparency,
		}),
	})
	-- No size of its own: it is the point the tag points at.
	local frame = Build.make("Frame", {
		Name = "TeammateDown",
		BackgroundTransparency = 1,
		Size = UDim2.new(),
		Visible = false,
		Parent = gui,
	}, { tag, pointer, scale })
	markers[player] = { frame = frame, root = root, scale = scale }
end

local function follow(camera: Camera)
	for _, marker in markers do
		local point, onScreen =
			camera:WorldToViewportPoint(marker.root.Position + Vector3.yAxis * HEIGHT)
		marker.frame.Visible = onScreen
		marker.frame.Position = UDim2.fromOffset(point.X, point.Y)
	end
end

local function update(gui: ScreenGui, player: Player)
	remove(player)
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if player:GetAttribute("Down") and root and root:IsA("BasePart") then
		add(gui, player, root)
	end
end

function TeammateMarkers.mount(gui: ScreenGui)
	local function watch(player: Player)
		if player == Players.LocalPlayer then
			return
		end
		local function onCharacter(character: Model)
			character.ChildAdded:Connect(function(child)
				if child.Name == "HumanoidRootPart" then
					update(gui, player) -- it streamed in
				end
			end)
			update(gui, player)
		end
		player:GetAttributeChangedSignal("Down"):Connect(function()
			update(gui, player)
		end)
		player.CharacterAdded:Connect(onCharacter)
		if player.Character then
			onCharacter(player.Character)
		end
	end
	Players.PlayerAdded:Connect(watch)
	Players.PlayerRemoving:Connect(remove)
	for _, player in Players:GetPlayers() do
		watch(player)
	end
	Layout.watch(function(metrics)
		currentScale = metrics.scale
		for _, marker in markers do
			marker.scale.Scale = currentScale
		end
	end)
	RunService.RenderStepped:Connect(function()
		local camera = Workspace.CurrentCamera
		if camera then
			follow(camera)
		end
	end)
end

return TeammateMarkers
