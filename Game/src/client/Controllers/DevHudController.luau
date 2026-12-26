--!strict
-- Studio-only text line for testing: the star level and why you look suspicious. Not the game's UI.
local Players = game:GetService("Players")
local Workspace = game:GetService("Workspace")

local DevHudController = {}

function DevHudController.init()
	local player = Players.LocalPlayer

	local gui = Instance.new("ScreenGui")
	gui.Name = "DevHud"
	gui.ResetOnSpawn = false

	local label = Instance.new("TextLabel")
	label.AnchorPoint = Vector2.new(0.5, 0)
	label.Position = UDim2.new(0.5, 0, 0, 4) -- under the objective line
	label.AutomaticSize = Enum.AutomaticSize.XY
	label.BackgroundColor3 = Color3.new(0, 0, 0)
	label.BackgroundTransparency = 0.4
	label.TextColor3 = Color3.new(1, 1, 1)
	label.TextSize = 11
	label.Font = Enum.Font.Code
	label.Parent = gui

	local function render()
		local stars = Workspace:GetAttribute("Stars") or 0
		local reason = player:GetAttribute("SuspiciousReason") or "nothing suspicious"
		label.Text = ` Stars: {stars} | {reason} | /arena /weapon /bag /card /down /calm `
	end
	Workspace:GetAttributeChangedSignal("Stars"):Connect(render)
	player:GetAttributeChangedSignal("SuspiciousReason"):Connect(render)
	render()

	gui.Parent = player:WaitForChild("PlayerGui")
end

return DevHudController
