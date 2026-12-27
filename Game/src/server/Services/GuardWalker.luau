--!strict
-- Walks one guard to a place, around walls. Call goTo every think; it never yields.
local PathfindingService = game:GetService("PathfindingService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local GuardConfig = require(ReplicatedStorage.Shared.Config.GuardConfig)

local WAYPOINT_REACHED = 2 -- studs
local GOAL_MOVED = 3 -- studs the goal may shift before a new path
local STUCK_SECONDS = 1.5 -- without moving a stud
-- Fits the widest guard (5 studs) with a little room. At 3 the 8 stud doorways only half work: guards
-- took the long way round the bank.
local AGENT = { AgentRadius = 2.75, AgentHeight = 6, AgentCanJump = false }
local TURN_PER_THINK = 0.4 -- share of the remaining turn
-- The floor beside a player who stands on a counter or the van.
local BESIDE_OFFSETS = {
	Vector3.new(4, -4, 0),
	Vector3.new(-4, -4, 0),
	Vector3.new(0, -4, 4),
	Vector3.new(0, -4, -4),
}

local GuardWalker = {}
GuardWalker.__index = GuardWalker

export type GuardWalker = typeof(setmetatable(
	{} :: {
		humanoid: Humanoid,
		root: BasePart,
		path: Path,
		waypoints: { PathWaypoint },
		index: number,
		goal: Vector3?,
		besideGoal: boolean, -- the path ends next to a goal nobody can walk to
		computing: boolean,
		nextPathAt: number,
		progressPosition: Vector3,
		progressAt: number,
	},
	GuardWalker
))

local function flatDistance(a: Vector3, b: Vector3): number
	return ((a - b) * Vector3.new(1, 0, 1)).Magnitude
end

function GuardWalker.new(humanoid: Humanoid, root: BasePart): GuardWalker
	return setmetatable({
		humanoid = humanoid,
		root = root,
		path = PathfindingService:CreatePath(AGENT),
		waypoints = {},
		index = 1,
		goal = nil,
		besideGoal = false,
		computing = false,
		nextPathAt = 0,
		progressPosition = root.Position,
		progressAt = 0,
	}, GuardWalker)
end

local function halt(self: GuardWalker)
	self.waypoints = {}
	self.goal = nil
	self.besideGoal = false
	self.humanoid:MoveTo(self.root.Position)
end

-- Stands still and forgets the path. The next goTo plans a new one at once.
function GuardWalker.stop(self: GuardWalker)
	halt(self)
	self.nextPathAt = 0
end

local function findPath(path: Path, from: Vector3, to: Vector3): { PathWaypoint }?
	local ok = pcall(function()
		path:ComputeAsync(from, to)
	end)
	return if ok and path.Status == Enum.PathStatus.Success then path:GetWaypoints() else nil
end

-- The shortest way to the floor beside a goal nobody can walk to. Asked for all at once, because
-- every request takes about 0.1 s.
local function findPathBeside(from: Vector3, goal: Vector3): { PathWaypoint }?
	local best: { PathWaypoint }? = nil
	local pending = #BESIDE_OFFSETS
	local thread = coroutine.running()
	for _, offset in BESIDE_OFFSETS do
		task.spawn(function()
			local found = findPath(PathfindingService:CreatePath(AGENT), from, goal + offset)
			if found and (best == nil or #found < #best) then
				best = found
			end
			pending -= 1
			if pending == 0 then
				task.defer(thread)
			end
		end)
	end
	coroutine.yield()
	return best
end

-- The first waypoint still ahead. The guard walked on while the path was made, so starting at the
-- beginning would send it back.
local function findNext(waypoints: { PathWaypoint }, position: Vector3): number
	local nearest, nearestDistance = 1, math.huge
	for index, waypoint in waypoints do
		local distance = flatDistance(position, waypoint.Position)
		if distance < nearestDistance then
			nearest, nearestDistance = index, distance
		end
	end
	local here, after = waypoints[nearest], waypoints[nearest + 1]
	if here and after then
		local passed = (position - here.Position):Dot(after.Position - here.Position) > 0
		return if passed then nearest + 1 else math.max(nearest, 2)
	end
	return math.max(nearest, 2) -- the first one is where the guard stood
end

local function computePath(self: GuardWalker, goal: Vector3)
	self.computing = true
	self.goal = goal
	task.spawn(function()
		local waypoints = findPath(self.path, self.root.Position, goal)
		local beside = false
		if not waypoints and self.goal == goal then
			waypoints = findPathBeside(self.root.Position, goal)
			beside = waypoints ~= nil
		end
		self.computing = false
		if self.goal ~= goal then
			return -- stopped or sent elsewhere while computing
		end
		self.nextPathAt = os.clock() + GuardConfig.RepathSeconds
		self.waypoints = waypoints or {} -- without a path the guard walks straight at the goal
		self.besideGoal = beside
		self.index = findNext(self.waypoints, self.root.Position)
	end)
end

local function isStuck(self: GuardWalker, now: number): boolean
	if flatDistance(self.root.Position, self.progressPosition) > 1 then
		self.progressPosition = self.root.Position
		self.progressAt = now
	end
	if now - self.progressAt < STUCK_SECONDS then
		return false
	end
	self.progressAt = now
	return true
end

-- Turns towards a place without walking.
function GuardWalker.face(self: GuardWalker, target: Vector3)
	local position = self.root.Position
	if flatDistance(position, target) > 0.1 then
		local facing = CFrame.lookAt(position, Vector3.new(target.X, position.Y, target.Z))
		self.root.CFrame = self.root.CFrame:Lerp(facing, TURN_PER_THINK)
	end
end

-- Returns true once within arriveDistance of the goal, or as near as it can get, and stands still.
function GuardWalker.goTo(self: GuardWalker, goal: Vector3, arriveDistance: number): boolean
	local position = self.root.Position
	local now = os.clock()
	if flatDistance(position, goal) <= arriveDistance then
		halt(self)
		self.progressAt = now
		return true
	end

	local planned = self.goal
	if planned == nil then
		self.progressAt = now -- a fresh walk, not a stuck one
	end
	local needsPath = isStuck(self, now)
		or planned == nil
		or (planned - goal).Magnitude > GOAL_MOVED
	if needsPath and not self.computing and now >= self.nextPathAt then
		computePath(self, goal)
	end

	while
		self.waypoints[self.index]
		and flatDistance(position, self.waypoints[self.index].Position) <= WAYPOINT_REACHED
	do
		self.index += 1
	end
	local waypoint = self.waypoints[self.index]
	if waypoint then
		self.humanoid:MoveTo(waypoint.Position)
	elseif self.besideGoal then
		halt(self)
		return true
	elseif not self.computing then
		self.humanoid:MoveTo(goal)
	end
	return false
end

return GuardWalker
