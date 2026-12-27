--!strict
-- Customers walk around the lobby. At the first star they run to the side and crouch there, scared,
-- until the next heist. The banana gun hurts them like guards. One who sees a player with a gun screams
-- after a moment: that gives a star and brings the guards nearby.
-- Clients read the attributes "CivilianState" (Calm, Running, Cowering, Down), "Health", "Warning" (0 to
-- 1, how close they are to screaming) and "Screaming" (true for a moment) on models tagged "Civilian".
-- Route: a Folder tagged "CivilianRoute", built like a patrol route; each gets one customer. With a
-- single point, someone stands there. Hiding places: a Folder tagged "CowerSpots" with parts named
-- 1, 2, 3..., each facing where the person looks.
-- Models: everyone from the folder ServerStorage.Characters.Customers in turn, else plain dummies.
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local Workspace = game:GetService("Workspace")

local CivilianConfig = require(ReplicatedStorage.Shared.Config.CivilianConfig)
local HealthConfig = require(ReplicatedStorage.Shared.Config.HealthConfig)
local StarConfig = require(ReplicatedStorage.Shared.Config.StarConfig)
local Detection = require(ReplicatedStorage.Shared.Detection)
local Bodies = require(script.Parent.Parent.Bodies)
local Npcs = require(script.Parent.Parent.Npcs)
local CivilianRules = require(script.Parent.CivilianRules)
local CombatRules = require(script.Parent.CombatRules)
local GuardAnimator = require(script.Parent.GuardAnimator)
local GuardService = require(script.Parent.GuardService)
local GuardWalker = require(script.Parent.GuardWalker)
local Sight = require(script.Parent.Sight)
local StarService = require(script.Parent.StarService)
local Stroll = require(script.Parent.Stroll)

local ROUTE_TAG = "CivilianRoute"
local SPOTS_TAG = "CowerSpots"
local CIVILIAN_TAG = "Civilian"
local THINK_SECONDS = 0.1
local TURN_SECONDS = 1 -- to face the lobby after crouching
local SKIN = Color3.fromRGB(234, 184, 146)
local CLOTHES = {
	Color3.fromRGB(196, 92, 84),
	Color3.fromRGB(88, 132, 196),
	Color3.fromRGB(110, 168, 96),
	Color3.fromRGB(214, 164, 72),
	Color3.fromRGB(150, 110, 180),
	Color3.fromRGB(90, 170, 170),
}

type State = "Calm" | "Running" | "Cowering" | "Down"
type Civilian = {
	model: Model,
	humanoid: Humanoid,
	root: BasePart,
	head: BasePart,
	walker: GuardWalker.GuardWalker,
	stroll: Stroll.Stroll,
	stopLegs: () -> (),
	home: CFrame,
	standing: CFrame, -- where it stood when it was knocked out
	health: number,
	state: State,
	stateSeconds: number,
	reactSeconds: number, -- stands frozen this long before it runs
	spot: BasePart?,
	meter: number, -- 0 to 1: how close it is to screaming
	screamLeft: number, -- seconds
}

local CivilianService = {}

local civilians: { [Instance]: Civilian } = {}
local created = 0

local function createModel(): Model
	created += 1
	local characters = ServerStorage:FindFirstChild("Characters")
	local folder = characters and characters:FindFirstChild("Customers")
	local templates = if folder then folder:GetChildren() else {}
	local template = templates[(created - 1) % math.max(#templates, 1) + 1]
	if template and template:IsA("Model") then
		return template:Clone()
	end
	return Npcs.createDummy(SKIN, CLOTHES[(created - 1) % #CLOTHES + 1])
end

local function setMeter(civilian: Civilian, meter: number)
	civilian.meter = meter
	-- Rounded, so a slow change does not send an update every think.
	civilian.model:SetAttribute("Warning", math.round(meter * 50) / 50)
end

local function setScream(civilian: Civilian, seconds: number)
	civilian.screamLeft = seconds
	civilian.model:SetAttribute("Screaming", if seconds > 0 then true else nil)
end

local function setState(civilian: Civilian, state: State)
	setMeter(civilian, 0)
	civilian.state = state
	civilian.stateSeconds = 0
	civilian.model:SetAttribute("CivilianState", state)
	civilian.humanoid.WalkSpeed = if state == "Running"
		then CivilianConfig.RunSpeed
		else CivilianConfig.WalkSpeed
	civilian.stroll:interrupt()
end

local function setHealth(civilian: Civilian, health: number)
	civilian.health = health
	civilian.model:SetAttribute("Health", health)
end

local function readSpots(): { BasePart }
	local folder = CollectionService:GetTagged(SPOTS_TAG)[1]
	return if folder then Npcs.readRoute(folder) else {}
end

-- Everyone who is calm runs for a hiding place.
local function panic()
	local people: { Civilian } = {}
	local positions: { Vector3 } = {}
	for _, civilian in civilians do
		if civilian.state == "Calm" then
			table.insert(people, civilian)
			table.insert(positions, civilian.root.Position)
		end
	end
	local spots = readSpots()
	local places: { Vector3 } = {}
	for _, spot in spots do
		table.insert(places, spot.Position)
	end
	local assigned = CivilianRules.assignSpots(positions, places)
	for index, civilian in people do
		local spot = assigned[index]
		civilian.spot = if spot then spots[spot] else nil
		civilian.reactSeconds = math.random() * CivilianConfig.ReactSeconds
		setState(civilian, "Running")
	end
end

local function add(route: Instance)
	local parts = Npcs.readRoute(route)
	if #parts == 0 then
		warn(`CivilianRoute {route:GetFullName()} has no parts named 1, 2, 3...`)
		return
	end
	local model = createModel()
	local humanoid = model:FindFirstChildOfClass("Humanoid")
	local root = model:FindFirstChild("HumanoidRootPart")
	local head = model:FindFirstChild("Head")
	if
		not (humanoid and root and root:IsA("BasePart") and head and head:IsA("BasePart"))
		or not route:IsDescendantOf(Workspace)
	then
		warn(`Could not add a customer for {route:GetFullName()}`)
		model:Destroy()
		return
	end
	model.Name = "Customer"
	model.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	humanoid.WalkSpeed = CivilianConfig.WalkSpeed
	humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	Npcs.placeOn(model, humanoid, root, parts[1])
	Bodies.markBystander(model)
	model:SetAttribute("CivilianState", "Calm")
	model:SetAttribute("Warning", 0)
	model:SetAttribute("Health", HealthConfig.CivilianHealth)
	model:AddTag(CIVILIAN_TAG)
	model.Parent = Workspace
	root:SetNetworkOwner(nil) -- a nearby player must not steer them
	local walker = GuardWalker.new(humanoid, root)
	civilians[route] = {
		model = model,
		humanoid = humanoid,
		root = root,
		head = head,
		walker = walker,
		stroll = Stroll.new(walker, parts, CivilianConfig),
		stopLegs = GuardAnimator.attach(humanoid),
		home = root.CFrame,
		standing = root.CFrame,
		health = HealthConfig.CivilianHealth,
		state = "Calm",
		stateSeconds = 0,
		reactSeconds = 0,
		spot = nil,
		meter = 0,
		screamLeft = 0,
	}
end

local function remove(route: Instance)
	local civilian = civilians[route]
	if civilian then
		civilians[route] = nil
		civilian.model:Destroy()
	end
end

-- How far away the nearest player is whom this customer sees with a gun, or nil.
local function findGun(civilian: Civilian, people: { Sight.Person }): number?
	local nearest: number? = nil
	for _, person in people do
		if
			person.player:GetAttribute("HoldingWeapon") == true
			and Sight.sees(
				civilian.head.Position,
				civilian.root.CFrame.LookVector,
				person,
				false,
				CivilianConfig.SightRange,
				CivilianConfig.SightHalfAngleDegrees
			)
		then
			local distance = (person.root.Position - civilian.root.Position).Magnitude
			nearest = math.min(nearest or distance, distance)
		end
	end
	return nearest
end

local function watch(civilian: Civilian, people: { Sight.Person }, dt: number)
	local distance = findGun(civilian, people)
	local fillSeconds = if distance
		then Detection.secondsToFill(
			distance,
			CivilianConfig.SightRange,
			CivilianConfig.NearNoticeSeconds,
			CivilianConfig.FarNoticeSeconds
		)
		else nil
	setMeter(
		civilian,
		Detection.stepMeter(civilian.meter, dt, fillSeconds, CivilianConfig.CalmDownSeconds)
	)
	if civilian.meter >= 1 then
		setMeter(civilian, 0)
		setScream(civilian, CivilianConfig.ScreamSeconds)
		StarService.raiseTo(StarConfig.ScreamStars) -- which makes everyone run
		GuardService.hear(civilian.root.Position, CivilianConfig.ScreamRange)
	end
end

local function think(civilian: Civilian, people: { Sight.Person }, dt: number)
	civilian.stateSeconds += dt
	if civilian.screamLeft > 0 then
		setScream(civilian, civilian.screamLeft - dt)
	end
	local spot = civilian.spot
	if civilian.state == "Calm" then
		civilian.stroll:step(dt)
		watch(civilian, people, dt)
	elseif civilian.state == "Running" and civilian.stateSeconds > civilian.reactSeconds then
		if
			not spot
			or civilian.walker:goTo(spot.Position, CivilianConfig.ArriveDistance)
			or civilian.stateSeconds > CivilianConfig.RunTimeoutSeconds
		then
			setState(civilian, "Cowering")
		end
	elseif civilian.state == "Cowering" and spot and civilian.stateSeconds < TURN_SECONDS then
		civilian.walker:face(civilian.root.Position + spot.CFrame.LookVector * 10)
	end
end

-- Takes health from a customer who was hit from this place. Returns true when that knocked them out, which lasts until
-- the next heist.
function CivilianService.hurt(model: Model, damage: number, from: Vector3): boolean
	for _, civilian in civilians do
		if civilian.model == model and civilian.state ~= "Down" then
			setHealth(civilian, CombatRules.afterHit(civilian.health, damage))
			if civilian.health > 0 then
				return false
			end
			civilian.standing = Bodies.getStanding(civilian.root)
			setScream(civilian, 0)
			setState(civilian, "Down")
			civilian.stopLegs()
			Bodies.layDown(civilian.humanoid, civilian.root, civilian.standing, from)
			return true
		end
	end
	return false
end

-- Everyone calm and back where they started (a new heist, or a test).
function CivilianService.reset()
	for _, civilian in civilians do
		if civilian.state == "Down" then
			Bodies.standUp(civilian.humanoid, civilian.root, civilian.standing)
		end
		civilian.spot = nil
		setHealth(civilian, HealthConfig.CivilianHealth)
		setScream(civilian, 0)
		setState(civilian, "Calm")
		civilian.stroll:restart()
		civilian.root.AssemblyLinearVelocity = Vector3.zero
		civilian.root.CFrame = civilian.home
	end
end

function CivilianService.init()
	CollectionService:GetInstanceAddedSignal(ROUTE_TAG):Connect(add)
	CollectionService:GetInstanceRemovedSignal(ROUTE_TAG):Connect(remove)
	for _, route in CollectionService:GetTagged(ROUTE_TAG) do
		task.spawn(add, route)
	end
	StarService.Changed:Connect(function(stars: number)
		if stars > 0 then
			panic()
		end
	end)
	task.spawn(function()
		while true do
			local dt = task.wait(THINK_SECONDS)
			local people = Sight.readPeople()
			for _, civilian in civilians do
				think(civilian, people, dt)
			end
		end
	end)
end

return CivilianService
