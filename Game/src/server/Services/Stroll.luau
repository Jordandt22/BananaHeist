--!strict
-- Walks someone who is not a guard along a route, over and over, with a wait at each point.
local GuardWalker = require(script.Parent.GuardWalker)

local Stroll = {}
Stroll.__index = Stroll

type Config = { ArriveDistance: number, PauseSeconds: number, LegTimeoutSeconds: number }

export type Stroll = typeof(setmetatable(
	{} :: {
		walker: GuardWalker.GuardWalker,
		points: { BasePart },
		config: Config,
		index: number,
		pauseLeft: number,
		legTime: number,
	},
	Stroll
))

function Stroll.new(walker: GuardWalker.GuardWalker, points: { BasePart }, config: Config): Stroll
	return setmetatable({
		walker = walker,
		points = points,
		config = config,
		index = 1,
		pauseLeft = 0,
		legTime = 0,
	}, Stroll)
end

function Stroll.step(self: Stroll, dt: number)
	if self.pauseLeft > 0 then
		self.pauseLeft -= dt
		return
	end
	self.legTime += dt
	local point = self.points[self.index]
	if
		self.walker:goTo(point.Position, self.config.ArriveDistance)
		or self.legTime > self.config.LegTimeoutSeconds
	then
		self.walker:stop()
		self.index = self.index % #self.points + 1
		self.pauseLeft = self.config.PauseSeconds
		self.legTime = 0
	end
end

-- Stands still and gives the leg a fresh start.
function Stroll.interrupt(self: Stroll)
	self.walker:stop()
	self.legTime = 0
end

-- From the first point again.
function Stroll.restart(self: Stroll)
	Stroll.interrupt(self)
	self.index = 1
	self.pauseLeft = self.config.PauseSeconds
end

return Stroll
