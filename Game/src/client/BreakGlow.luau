--!strict
-- The orange glow on the wall section or counter that your bazooka is aimed at. Only you see it.
local Workspace = game:GetService("Workspace")

local ORANGE = Color3.fromRGB(255, 140, 20)

local BreakGlow = {}

local glow = Instance.new("Highlight")
glow.Name = "BreakGlow"
glow.FillColor = ORANGE
glow.FillTransparency = 0.55
glow.OutlineColor = ORANGE
glow.DepthMode = Enum.HighlightDepthMode.Occluded
glow.Enabled = false

-- nil for nothing.
function BreakGlow.show(model: Model?)
	if glow.Adornee ~= model then
		glow.Adornee = model
		glow.Enabled = model ~= nil
		glow.Parent = Workspace
	end
end

return BreakGlow
