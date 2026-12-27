--!strict
-- Studio-only text line for testing: stars, health, shots, peels, the drill and why you look suspicious. Not the game's UI.
local Players = game:GetService("Players")
local Workspace = game:GetService("Workspace")

local DevHudController = {}

function DevHudController.init()
	local player = Players.LocalPlayer

	local gui = Instance.new("ScreenGui")
	gui.Name = "DevHud"
	gui.ResetOnSpawn = false

	local label = Instance.new("TextLabel")
	label.AnchorPoint = Vector2.new(0.5, 1)
	label.Position = UDim2.fromScale(0.5, 1) -- out of the way of the real UI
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
		local health, ammo = player:GetAttribute("Health") or 0, player:GetAttribute("Ammo") or 0
		local drilled = math.round((Workspace:GetAttribute("DrillProgress") or 0) * 100)
		local drill = `{Workspace:GetAttribute("DrillState")} {drilled}%`
		local peels = player:GetAttribute("Peels") or 0
		label.Text = ` Stars: {stars} | Health: {health} | Shots: {ammo} | Peels: {peels} | Drill: {drill} | {reason} `
			.. "| /go /arena /weapon /ammo /peel /bag /card /drill /hurt /down /star /calm "
	end
	for _, name in { "Stars", "DrillState", "DrillProgress" } do
		Workspace:GetAttributeChangedSignal(name):Connect(render)
	end
	for _, name in { "SuspiciousReason", "Health", "Ammo", "Peels" } do
		player:GetAttributeChangedSignal(name):Connect(render)
	end
	render()

	gui.Parent = player:WaitForChild("PlayerGui")
end

return DevHudController
