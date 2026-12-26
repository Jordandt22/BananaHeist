--!strict
-- The bank manager wanders his office with the keycard on his back. With the banana gun pointed at him
-- he stands still with his hands up. He does not notice players otherwise: that comes with the
-- civilians.
-- Clients read the attribute "HandsUp" on the model tagged "Manager".
-- Route: a Folder tagged "ManagerRoute" holding parts named 1, 2, 3...
-- Model: ServerStorage.Characters.Manager, else a plain dummy in a plum suit.
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local Workspace = game:GetService("Workspace")

local ManagerConfig = require(ReplicatedStorage.Shared.Config.ManagerConfig)
local Npcs = require(script.Parent.Parent.Npcs)
local GuardAnimator = require(script.Parent.GuardAnimator)
local GuardWalker = require(script.Parent.GuardWalker)

local ROUTE_TAG = "ManagerRoute"
local MANAGER_TAG = "Manager"
local THINK_SECONDS = 0.1
local SKIN = Color3.fromRGB(234, 184, 146)
local SUIT = Color3.fromRGB(142, 69, 133)

local ManagerService = {}

local frozenUntil = 0

local function createModel(): Model
	local characters = ServerStorage:FindFirstChild("Characters")
	local template = characters and characters:FindFirstChild("Manager")
	return if template and template:IsA("Model")
		then template:Clone()
		else Npcs.createDummy(SKIN, SUIT)
end

local function wander(model: Model, walker: GuardWalker.GuardWalker, parts: { BasePart })
	local index, pauseLeft, legTime = 1, 0, 0
	while model.Parent do
		local dt = task.wait(THINK_SECONDS)
		local frozen = os.clock() < frozenUntil
		if frozen ~= (model:GetAttribute("HandsUp") == true) then
			model:SetAttribute("HandsUp", if frozen then true else nil)
			walker:stop()
			legTime = 0
		end
		if frozen then
			continue
		end
		if pauseLeft > 0 then
			pauseLeft -= dt
			continue
		end
		legTime += dt
		if
			walker:goTo(parts[index].Position, ManagerConfig.ArriveDistance)
			or legTime > ManagerConfig.LegTimeoutSeconds
		then
			walker:stop()
			index = index % #parts + 1
			pauseLeft = ManagerConfig.PauseSeconds
			legTime = 0
		end
	end
end

local function add(route: Instance, onReady: (Model) -> ())
	local parts = Npcs.readRoute(route)
	if #parts == 0 then
		warn(`ManagerRoute {route:GetFullName()} has no parts named 1, 2, 3...`)
		return
	end
	local model = createModel()
	local humanoid = model:FindFirstChildOfClass("Humanoid")
	local root = model:FindFirstChild("HumanoidRootPart")
	if not (humanoid and root and root:IsA("BasePart")) then
		warn("The manager model needs a Humanoid and a HumanoidRootPart")
		model:Destroy()
		return
	end
	model.Name = "Manager"
	model.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	humanoid.WalkSpeed = ManagerConfig.WalkSpeed
	humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	Npcs.placeOn(model, humanoid, root, parts[1])
	model:AddTag(MANAGER_TAG)
	model.Parent = Workspace
	root:SetNetworkOwner(nil) -- a nearby player must not steer him
	GuardAnimator.attach(humanoid)
	onReady(model)
	wander(model, GuardWalker.new(humanoid, root), parts)
end

-- Freezes him from now on for this long.
function ManagerService.holdUp(seconds: number)
	frozenUntil = math.max(frozenUntil, os.clock() + seconds)
end

-- Back to his walk (a new heist).
function ManagerService.reset()
	frozenUntil = 0
end

-- Adds the manager and calls onReady with his model. There is only one, on the first route.
function ManagerService.init(onReady: (Model) -> ())
	local found = false
	local function onRoute(route: Instance)
		if not found then
			found = true
			task.spawn(add, route, onReady)
		end
	end
	CollectionService:GetInstanceAddedSignal(ROUTE_TAG):Connect(onRoute)
	for _, route in CollectionService:GetTagged(ROUTE_TAG) do
		onRoute(route)
	end
end

return ManagerService
