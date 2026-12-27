--!strict
-- Guards walk patrol routes, watch for suspicious players and raise the first star. A guard who
-- spots someone chases them, searches where it lost them, then goes back to its patrol. GuardAttack
-- does the hitting and shooting. A few hits from the banana gun knock a guard out until the next
-- heist, and its noise makes the others come and look. One who slips gets up again by itself.
--
-- Route: a Folder or Model tagged "GuardPatrol" holding parts named 1, 2, 3... Each route gets one
-- guard, who walks the parts in order and loops, around anything in the way.
-- Extra guards at 3 stars: a Folder tagged "GuardArrival" with parts named 1, 2...; one guard comes in at
-- each.
-- Guard models: a random one from the folder ServerStorage.Characters.Guards, else a plain dummy
-- marked "Placeholder".
-- Clients read the attributes "Warning" (0 to 1), "WarningUserId" (who it is about), "GuardState" and
-- "Health" on models tagged "Guard", and "Slipped" while one lies down only for a moment.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local Workspace = game:GetService("Workspace")

local Detection = require(ReplicatedStorage.Shared.Detection)
local DetectionConfig = require(ReplicatedStorage.Shared.Config.DetectionConfig)
local GuardConfig = require(ReplicatedStorage.Shared.Config.GuardConfig)
local HealthConfig = require(ReplicatedStorage.Shared.Config.HealthConfig)
local MovementConfig = require(ReplicatedStorage.Shared.Config.MovementConfig)
local StarConfig = require(ReplicatedStorage.Shared.Config.StarConfig)
local Bodies = require(script.Parent.Parent.Bodies)
local Characters = require(script.Parent.Parent.Characters)
local Npcs = require(script.Parent.Parent.Npcs)
local CombatRules = require(script.Parent.CombatRules)
local Bullets = require(script.Parent.Bullets)
local GuardAnimator = require(script.Parent.GuardAnimator)
local GuardAttack = require(script.Parent.GuardAttack)
local GuardBrain = require(script.Parent.GuardBrain)
local GuardWalker = require(script.Parent.GuardWalker)
local InjuryService = require(script.Parent.InjuryService)
local MovementService = require(script.Parent.MovementService)
local StarService = require(script.Parent.StarService)
local SuspicionService = require(script.Parent.SuspicionService)

local ROUTE_TAG = "GuardPatrol"
local GUARD_TAG = "Guard"
local ARRIVAL_TAG = "GuardArrival"
local CIVILIAN_TAG = "Civilian"
local DUMMY_COLOR = Color3.fromRGB(163, 162, 165) -- the default black is hard to see

local SPEEDS: { [GuardBrain.State]: number } = {
	Patrol = GuardConfig.WalkSpeed,
	Suspicious = GuardConfig.WalkSpeed,
	Chase = GuardConfig.ChaseSpeed,
	Search = GuardConfig.SearchSpeed,
	Down = 0,
}

type Guard = {
	model: Model,
	humanoid: Humanoid,
	root: BasePart,
	head: BasePart,
	walker: GuardWalker.GuardWalker,
	attack: GuardAttack.GuardAttack,
	stopLegs: () -> (),
	points: { Vector3 },
	index: number,
	pauseLeft: number,
	legTime: number,
	meter: number,
	state: GuardBrain.State,
	target: Player?, -- who it is chasing or looking for
	lastSeenAt: Vector3, -- where the target was
	unseenSeconds: number,
	searchSeconds: number,
	searchGoal: Vector3?, -- nil until it reaches the last sighting
	health: number,
	standing: CFrame, -- where it stood when it was knocked down
	upAt: number?, -- when it gets up again after a slip; nil when knocked out
	wasHunting: boolean, -- chasing or searching when it slipped
	home: CFrame, -- where its route starts
	isBackup: boolean, -- came in from the street, for this heist only
}

type Person = {
	player: Player,
	head: Vector3, -- lower while crouching
	root: BasePart,
	suspicious: boolean,
	crouching: boolean,
}

local GuardService = {}

local guards: { [Instance]: Guard } = {}
local watching = true
local heist = 0 -- goes up with every new heist

local sightParams = RaycastParams.new()
sightParams.FilterType = Enum.RaycastFilterType.Exclude

local function createModel(): Model
	local characters = ServerStorage:FindFirstChild("Characters")
	local folder = characters and characters:FindFirstChild("Guards")
	local templates = if folder then folder:GetChildren() else {}
	if #templates > 0 then
		local template = templates[math.random(#templates)]
		if template:IsA("Model") then
			return template:Clone()
		end
		warn(`{template:GetFullName()} is not a Model; using the dummy`)
	end
	return Npcs.createDummy(DUMMY_COLOR, DUMMY_COLOR)
end

local function setState(guard: Guard, state: GuardBrain.State)
	if guard.state == state then
		return
	end
	guard.state = state
	guard.model:SetAttribute("GuardState", state)
	guard.humanoid.WalkSpeed = SPEEDS[state]
	if state == "Search" then
		guard.attack:cancel() -- keeps the weapon in its hand
	elseif state ~= "Chase" then
		guard.attack:putAway()
	end
	guard.walker:stop()
	guard.legTime = 0
	guard.searchSeconds = 0
	guard.searchGoal = nil
end

local function setHealth(guard: Guard, health: number)
	guard.health = health
	guard.model:SetAttribute("Health", health)
end

local function setMeter(guard: Guard, meter: number)
	guard.meter = meter
	-- Rounded, so a slow change does not send an update every think.
	guard.model:SetAttribute("Warning", math.round(meter * 50) / 50)
	if meter == 0 then
		guard.model:SetAttribute("WarningUserId", nil)
	end
end

-- `key` is what the guard belongs to: its route, or the spot where it arrives.
local function createGuard(key: Instance, spot: BasePart, points: { Vector3 }): Guard?
	local model = createModel()
	local humanoid = model:FindFirstChildOfClass("Humanoid")
	local root = model:FindFirstChild("HumanoidRootPart")
	local head = model:FindFirstChild("Head")
	if
		not (humanoid and root and root:IsA("BasePart") and head and head:IsA("BasePart"))
		or not key:IsDescendantOf(Workspace)
	then
		warn(`Could not add a guard for {key:GetFullName()}`)
		model:Destroy()
		return nil
	end

	model.Name = "Guard"
	model.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	humanoid.WalkSpeed = GuardConfig.WalkSpeed
	humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	Npcs.placeOn(model, humanoid, root, spot)
	Bodies.markGuard(model)
	model:SetAttribute("GuardState", "Patrol")
	model:SetAttribute("Warning", 0)
	model:SetAttribute("Health", HealthConfig.GuardHealth)
	model:AddTag(GUARD_TAG)
	model.Parent = Workspace
	root:SetNetworkOwner(nil) -- a nearby player must not steer the guard
	local stopLegs = GuardAnimator.attach(humanoid)

	local guard: Guard = {
		model = model,
		humanoid = humanoid,
		root = root,
		head = head,
		walker = GuardWalker.new(humanoid, root),
		attack = GuardAttack.new(model, root, head, sightParams),
		stopLegs = stopLegs,
		points = points,
		index = 1,
		pauseLeft = GuardConfig.PauseSeconds,
		legTime = 0,
		meter = 0,
		state = "Patrol",
		target = nil,
		lastSeenAt = root.Position,
		unseenSeconds = 0,
		searchSeconds = 0,
		searchGoal = nil,
		health = HealthConfig.GuardHealth,
		standing = root.CFrame,
		upAt = nil,
		wasHunting = false,
		home = root.CFrame,
		isBackup = false,
	}
	guards[key] = guard
	return guard
end

local function addGuard(route: Instance)
	local parts = Npcs.readRoute(route)
	if #parts == 0 then
		warn(`GuardPatrol {route:GetFullName()} has no parts named 1, 2, 3...`)
		return
	end
	local points: { Vector3 } = {}
	for _, part in parts do
		table.insert(points, part.Position)
	end
	createGuard(route, parts[1], points)
end

local function removeGuard(key: Instance)
	local guard = guards[key]
	if guard then
		guards[key] = nil
		guard.model:Destroy()
	end
end

local function patrol(guard: Guard, dt: number)
	if guard.pauseLeft > 0 then
		guard.pauseLeft -= dt
		return
	end
	guard.legTime += dt
	if
		guard.walker:goTo(guard.points[guard.index], GuardConfig.ArriveDistance)
		or guard.legTime > GuardConfig.LegTimeoutSeconds
	then
		guard.walker:stop()
		guard.index = guard.index % #guard.points + 1
		guard.pauseLeft = GuardConfig.PauseSeconds
		guard.legTime = 0
	end
end

-- A spot near the last sighting with nothing in between.
local function pickSearchGoal(guard: Guard): Vector3
	local angle = math.random() * 2 * math.pi
	local direction = Vector3.new(math.cos(angle), 0, math.sin(angle))
	local hit =
		Workspace:Raycast(guard.lastSeenAt, direction * GuardConfig.SearchRadius, sightParams)
	local reach = if hit then math.max(hit.Distance - 3, 0) else GuardConfig.SearchRadius
	return guard.lastSeenAt + direction * reach
end

-- First to the last sighting, then around it. The search time starts on arrival.
local function search(guard: Guard, dt: number)
	local goal = guard.searchGoal
	if not goal then
		guard.legTime += dt
		if
			guard.walker:goTo(guard.lastSeenAt, GuardConfig.ArriveDistance)
			or guard.legTime > GuardConfig.LegTimeoutSeconds
		then
			guard.searchGoal = pickSearchGoal(guard)
		end
		return
	end
	guard.searchSeconds += dt
	setMeter(guard, 1 - math.min(guard.searchSeconds / GuardConfig.SearchSeconds, 1))
	if guard.walker:goTo(goal, GuardConfig.ArriveDistance) then
		guard.searchGoal = pickSearchGoal(guard)
	end
end

-- Every player who is up, and what a sight line passes through (people and zones).
local function readPlayers(): { Person }
	local people: { Person } = {}
	local ignore: { Instance } = CollectionService:GetTagged(SuspicionService.ZONE_TAG)
	for _, guard in guards do
		table.insert(ignore, guard.model)
	end
	for _, civilian in CollectionService:GetTagged(CIVILIAN_TAG) do
		table.insert(ignore, civilian)
	end
	for _, player in Players:GetPlayers() do
		local character = player.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		local root = character and character:FindFirstChild("HumanoidRootPart")
		local head = character and character:FindFirstChild("Head")
		local reason: string? = nil
		if character then
			table.insert(ignore, character)
		end
		if
			humanoid
			and humanoid.Health > 0
			and watching
			and InjuryService.canBeCaught(player)
			and root
			and root:IsA("BasePart")
			and head
			and head:IsA("BasePart")
		then
			reason = SuspicionService.getReason(player, root.Position)
			local crouching = MovementService.isCrouching(player)
			local drop = if crouching then MovementConfig.CrouchDrop else 0
			table.insert(people, {
				player = player,
				head = head.Position - Vector3.yAxis * drop,
				root = root,
				suspicious = reason ~= nil,
				crouching = crouching,
			})
		end
		player:SetAttribute("SuspiciousReason", reason)
	end
	sightParams.FilterDescendantsInstances = ignore
	return people
end

local function canSee(guard: Guard, target: Vector3, range: number): boolean
	local eye = guard.head.Position
	return Detection.isInCone(
		eye,
		guard.root.CFrame.LookVector,
		target,
		range,
		DetectionConfig.SightHalfAngleDegrees
	) and Workspace:Raycast(eye, target - eye, sightParams) == nil
end

-- The nearest player in view worth reacting to. A guard who already spotted someone still knows
-- them after they drop the bag or leave the staff area.
local function nearestSeen(guard: Guard, people: { Person }): (Person?, number)
	local nearest: Person?, nearestDistance = nil, math.huge
	for _, person in people do
		local known = person.player == guard.target
		local range = Detection.getSightRange(
			person.crouching,
			known,
			DetectionConfig.SightRange,
			DetectionConfig.CrouchRangeFactor
		)
		if
			(person.suspicious or known)
			and (canSee(guard, person.head, range) or canSee(guard, person.root.Position, range))
		then
			local distance = (person.root.Position - guard.root.Position).Magnitude
			if distance < nearestDistance then
				nearest, nearestDistance = person, distance
			end
		end
	end
	return nearest, nearestDistance
end

local function findPerson(people: { Person }, player: Player?): Person?
	for _, person in people do
		if person.player == player then
			return person
		end
	end
	return nil
end

-- Goes to look at a place, also when it was already searching somewhere else.
local function investigate(guard: Guard, position: Vector3)
	guard.target = nil
	guard.lastSeenAt = position
	guard.legTime = 0
	guard.searchSeconds = 0
	guard.searchGoal = nil
	setMeter(guard, 1)
	guard.model:SetAttribute("WarningUserId", nil) -- it only heard something
	setState(guard, "Search") -- one who is searching already keeps walking, and changes course
end

-- Where the player nearest to a place is, of those who are up.
local function findNearestPlayer(position: Vector3): Vector3?
	local nearest: Vector3?, nearestDistance = nil, math.huge
	for _, player in Players:GetPlayers() do
		local _, root = Characters.getParts(player.Character)
		if root and InjuryService.canBeCaught(player) then
			local distance = (root.Position - position).Magnitude
			if distance < nearestDistance then
				nearest, nearestDistance = root.Position, distance
			end
		end
	end
	return nearest
end

-- More guards come in from the street and go to where a player was. After that each one takes over a
-- patrol route that another guard walks too.
local function callBackup()
	if StarService.get() < StarConfig.BackupStars then
		return -- a new heist started in between
	end
	local routes: { { Vector3 } } = {}
	for _, guard in guards do
		if guard.isBackup then
			return -- already here
		end
		table.insert(routes, guard.points)
	end
	local folder = CollectionService:GetTagged(ARRIVAL_TAG)[1]
	if not folder or #routes == 0 then
		return
	end
	local ours = heist
	for index, spot in Npcs.readRoute(folder) do
		if index > 1 then
			task.wait(StarConfig.BackupGapSeconds) -- or they run as one
			if heist ~= ours then
				return -- a new heist started meanwhile
			end
		end
		local guard = createGuard(spot, spot, routes[(index - 1) % #routes + 1])
		if guard then
			guard.isBackup = true
			investigate(guard, findNearestPlayer(spot.Position) or guard.points[1])
		end
	end
end

local function getUp(guard: Guard)
	guard.upAt = nil
	guard.model:SetAttribute("Slipped", nil)
	Bodies.standUp(guard.humanoid, guard.root, guard.standing)
	guard.root:SetNetworkOwner(nil) -- lying down gave this up
end

-- Up again after a slip. It lost sight of whoever it was after, so it looks where it last saw them.
local function recover(guard: Guard)
	getUp(guard)
	if guard.wasHunting then
		investigate(guard, guard.lastSeenAt)
	else
		guard.pauseLeft = GuardConfig.PauseSeconds
		setState(guard, "Patrol")
	end
end

local function think(guard: Guard, people: { Person }, dt: number)
	if guard.state == "Down" then
		if guard.upAt and os.clock() >= guard.upAt then
			recover(guard)
		end
		return
	end

	local seen, distance = nearestSeen(guard, people)
	if seen then
		guard.model:SetAttribute("WarningUserId", seen.player.UserId)
	end
	local spotted = guard.state == "Chase" or guard.state == "Search"

	if not spotted then
		local fillSeconds = if seen
			then Detection.secondsToFill(
				distance,
				DetectionConfig.SightRange,
				DetectionConfig.NearFillSeconds,
				DetectionConfig.FarFillSeconds
			) * (if seen.crouching then DetectionConfig.CrouchFillFactor else 1)
			else nil
		setMeter(
			guard,
			Detection.stepMeter(guard.meter, dt, fillSeconds, DetectionConfig.DrainSeconds)
		)
	end

	if seen and (spotted or guard.meter >= 1) then
		guard.target = seen.player
		guard.lastSeenAt = seen.root.Position
		guard.unseenSeconds = 0
	elseif not guard.attack:isSwinging() then -- it finishes a swing it started
		guard.unseenSeconds += dt
	end

	local wanted = guard.target
	local before = guard.state
	setState(
		guard,
		GuardBrain.next(before, {
			meter = guard.meter,
			seesPlayer = seen ~= nil,
			unseenSeconds = guard.unseenSeconds,
			searchSeconds = guard.searchSeconds,
			targetDown = wanted ~= nil and InjuryService.isDown(wanted),
		}, GuardConfig)
	)

	if guard.state == "Chase" then
		if before ~= "Chase" then
			setMeter(guard, 1)
			StarService.raiseTo(StarConfig.SpottedStars)
		end
		-- Just out of view it still knows where the player went, so corners do not end a chase.
		local target = findPerson(people, guard.target)
		if target then
			guard.lastSeenAt = target.root.Position
		end
		local inView = seen ~= nil and seen.player == guard.target
		guard.humanoid.WalkSpeed = guard.attack:step(target, inView, people)
		if guard.walker:goTo(guard.lastSeenAt, GuardConfig.ChaseStopDistance) then
			guard.walker:face(guard.lastSeenAt)
		end
	elseif guard.state == "Search" then
		search(guard, dt)
	elseif guard.state == "Patrol" then
		if before == "Search" or before == "Chase" then
			guard.target = nil
			guard.pauseLeft = GuardConfig.PauseSeconds
			setMeter(guard, 0)
		end
		patrol(guard, dt)
	end
end

-- Guards only notice and chase players while the heist is on.
function GuardService.setWatching(on: boolean)
	watching = on
end

local function fall(guard: Guard)
	guard.standing = Bodies.getStanding(guard.root)
	guard.target = nil
	setMeter(guard, 0)
	setState(guard, "Down")
	guard.stopLegs()
	Bodies.layDown(guard.humanoid, guard.root, guard.standing)
end

-- Takes health from a guard who was hit from this place. Returns true when that knocked it out, which
-- lasts until the next heist. Otherwise it comes to look where the shot came from.
function GuardService.hurt(model: Model, damage: number, from: Vector3): boolean
	for _, guard in guards do
		if guard.model == model and guard.state ~= "Down" then
			setHealth(guard, CombatRules.afterHit(guard.health, damage))
			if guard.health == 0 then
				fall(guard)
				return true
			end
			if guard.state ~= "Chase" then
				investigate(guard, from)
			end
			return false
		end
	end
	return false
end

-- A guard who stands here falls, loses no health and gets up by itself. Returns whether one did.
function GuardService.slip(
	position: Vector3,
	radius: number,
	height: number,
	seconds: number
): boolean
	for _, guard in guards do
		if
			guard.state ~= "Down"
			and CombatRules.isNear(guard.root.Position - position, radius, height)
		then
			guard.wasHunting = guard.state == "Chase" or guard.state == "Search"
			fall(guard)
			guard.upAt = os.clock() + seconds
			guard.model:SetAttribute("Slipped", true)
			return true
		end
	end
	return false
end

-- A loud noise: guards near enough go and look, unless they are busy chasing.
function GuardService.hear(position: Vector3, range: number)
	for _, guard in guards do
		if
			guard.state ~= "Down"
			and guard.state ~= "Chase"
			and (guard.root.Position - position).Magnitude <= range
		then
			investigate(guard, position)
		end
	end
end

-- Back to an unspotted patrol at the start of the route (a new heist, or a test). Left where it was, a
-- guard could be shut in the vault.
function GuardService.reset()
	heist += 1
	for key, guard in table.clone(guards) do
		if guard.isBackup then
			removeGuard(key)
			continue
		end
		if guard.state == "Down" then
			getUp(guard)
		end
		guard.target = nil
		setHealth(guard, HealthConfig.GuardHealth)
		setMeter(guard, 0)
		setState(guard, "Patrol")
		guard.walker:stop()
		guard.index = 1
		guard.pauseLeft = GuardConfig.PauseSeconds
		guard.legTime = 0
		guard.root.AssemblyLinearVelocity = Vector3.zero
		guard.root.CFrame = guard.home
	end
end

function GuardService.init()
	Bullets.init()
	StarService.Changed:Connect(function(stars: number)
		if stars >= StarConfig.BackupStars then
			task.defer(callBackup) -- not in the middle of a round of thinking
		end
	end)
	CollectionService:GetInstanceAddedSignal(ROUTE_TAG):Connect(addGuard)
	CollectionService:GetInstanceRemovedSignal(ROUTE_TAG):Connect(removeGuard)
	for _, route in CollectionService:GetTagged(ROUTE_TAG) do
		task.spawn(addGuard, route)
	end

	task.spawn(function()
		while true do
			local dt = task.wait(1 / DetectionConfig.ThinksPerSecond)
			local people = readPlayers()
			for route, guard in guards do
				if guard.model.Parent then
					think(guard, people, dt)
				else
					guards[route] = nil
				end
			end
		end
	end)
end

return GuardService
