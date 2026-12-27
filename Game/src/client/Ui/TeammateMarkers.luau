--!strict
-- A tag over a teammate who is down, seen through walls, so the crew can find them.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Build = require(script.Parent.Build)
local Theme = require(script.Parent.Theme)
local WorldTag = require(script.Parent.WorldTag)

local HEIGHT = 2.5 -- studs above the body, which lies flat

type Marker = { tag: WorldTag.Tag, root: BasePart }

local TeammateMarkers = {}

local markers: { [Player]: Marker } = {}

local function remove(player: Player)
	local marker = markers[player]
	if marker then
		markers[player] = nil
		WorldTag.destroy(marker.tag)
	end
end

local function add(gui: ScreenGui, player: Player, root: BasePart)
	local tag = WorldTag.create(gui, "TeammateDown", {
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
	markers[player] = { tag = tag, root = root }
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
	RunService.RenderStepped:Connect(function()
		local camera = Workspace.CurrentCamera
		if camera then
			for _, marker in markers do
				WorldTag.follow(marker.tag, camera, marker.root.Position + Vector3.yAxis * HEIGHT)
			end
		end
	end)
end

return TeammateMarkers
