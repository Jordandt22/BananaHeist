--!strict
-- The heist's star level. Clients read the workspace attribute "Stars".
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local StarConfig = require(ReplicatedStorage.Shared.Config.StarConfig)

local StarService = {}

local stars = 0

local function set(level: number)
	stars = level
	Workspace:SetAttribute("Stars", level)
end

function StarService.get(): number
	return stars
end

-- Stars only go up during a heist.
function StarService.raiseTo(level: number)
	set(math.max(stars, math.min(level, StarConfig.MaxStars)))
end

function StarService.reset()
	set(0)
end

return StarService
