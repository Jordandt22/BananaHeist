--!strict
-- Which part of the game it is, from what the server publishes.
local Workspace = game:GetService("Workspace")

local Phase = {}

-- The crew gathers at the van, before the heist.
function Phase.isGathering(): boolean
	return Workspace:GetAttribute("HeistState") == "Gathering"
end

function Phase.isPlaying(): boolean
	return Workspace:GetAttribute("HeistState") == "Playing"
end

-- When your health, your toolbar and the controls are on screen.
function Phase.isActive(): boolean
	return Phase.isGathering() or Phase.isPlaying()
end

return Phase
