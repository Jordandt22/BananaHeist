--!strict
-- The heist's star level. It goes up when players are spotted or shoot, when someone is knocked out, and
-- as time passes after the first star. Clients read the workspace attribute "Stars".
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local StarConfig = require(ReplicatedStorage.Shared.Config.StarConfig)
local StarRules = require(script.Parent.StarRules)

local StarService = {}

local changed = Instance.new("BindableEvent")
StarService.Changed = changed.Event -- fires with the new level

local stars = 0
local secondsAtLevel = 0

local function set(level: number)
	if level == stars then
		return
	end
	stars = level
	secondsAtLevel = 0
	Workspace:SetAttribute("Stars", level)
	changed:Fire(level)
end

function StarService.get(): number
	return stars
end

-- Stars only go up during a heist.
function StarService.raiseTo(level: number)
	set(StarRules.raiseTo(stars, level, StarConfig))
end

function StarService.add()
	set(StarRules.add(stars, StarConfig))
end

function StarService.reset()
	set(0)
end

function StarService.init()
	Workspace:SetAttribute("Stars", stars)
	RunService.Heartbeat:Connect(function(dt)
		if Workspace:GetAttribute("HeistState") == "Playing" then
			secondsAtLevel += dt
			set(StarRules.afterSeconds(stars, secondsAtLevel, StarConfig))
		end
	end)
end

return StarService
