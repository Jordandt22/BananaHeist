--!strict
-- The vault door: a part or model tagged "VaultDoor". Without one the vault stands open.
-- A model with the attribute "SwingDegrees" turns that far about its pivot, which must stand upright on
-- the hinge. Its part "Wheel", if any, spins first, about the wheel's own Z axis. Any other door slides
-- along its own X axis by its width.
-- A moving door stops nobody, and after that it only turns solid once nobody stands in it.
-- Clients read the workspace attribute "VaultOpen", which is true from the moment the door starts.
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local VaultConfig = require(ReplicatedStorage.Shared.Config.VaultConfig)

local DOOR_TAG = "VaultDoor"
local WHEEL_NAME = "Wheel"

type Door = {
	instance: PVInstance,
	closed: CFrame,
	width: number,
	swingDegrees: number?,
	wheel: BasePart?,
	wheelOffset: CFrame, -- from the pivot
	solids: { BasePart }, -- what stops people while the door stands still
	isSolid: boolean, -- whether they stop people now
}

local VaultService = {}

local doors: { [Instance]: Door } = {}
local open = false
local seconds = 0 -- since the door started to open

local function setSolid(door: Door, isSolid: boolean)
	if door.isSolid ~= isSolid then
		door.isSolid = isSolid
		for _, part in door.solids do
			part.CanCollide = isSolid
		end
	end
end

local function isSomeoneInside(door: Door): boolean
	for _, part in door.solids do
		for _, other in Workspace:GetPartsInPart(part) do
			local model = other:FindFirstAncestorOfClass("Model")
			if model and model:FindFirstChildOfClass("Humanoid") then
				return true
			end
		end
	end
	return false
end

local function getWheelSeconds(door: Door): number
	return if door.wheel then VaultConfig.WheelSeconds else 0
end

local function pose(door: Door)
	local wheelSeconds = getWheelSeconds(door)
	local share = math.clamp((seconds - wheelSeconds) / VaultConfig.OpenSeconds, 0, 1)
	if not door.swingDegrees then
		door.instance:PivotTo(door.closed * CFrame.new(door.width * share, 0, 0))
		return
	end
	-- The angle itself is eased: a CFrame lerp over half a turn could go the wrong way round.
	local eased = TweenService:GetValue(share, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
	local pivot = door.closed * CFrame.Angles(0, math.rad(door.swingDegrees * eased), 0)
	door.instance:PivotTo(pivot)
	if door.wheel then
		local turned = math.clamp(seconds / wheelSeconds, 0, 1) * VaultConfig.WheelDegrees
		door.wheel.CFrame = pivot * door.wheelOffset * CFrame.Angles(0, 0, math.rad(turned))
	end
end

local function setOpen(isOpen: boolean)
	open = isOpen
	Workspace:SetAttribute("VaultOpen", isOpen)
end

function VaultService.isOpen(): boolean
	return open
end

function VaultService.open()
	setOpen(true)
end

-- Shut again at once (a new heist).
function VaultService.reset()
	setOpen(next(doors) == nil)
	seconds = 0
	for _, door in doors do
		setSolid(door, false)
		pose(door)
	end
end

local function getWidth(instance: PVInstance): number
	if instance:IsA("BasePart") then
		return instance.Size.X
	end
	local _, size = (instance :: Model):GetBoundingBox()
	return size.X
end

local function addDoor(instance: Instance)
	if not instance:IsA("PVInstance") then
		warn(`VaultDoor {instance:GetFullName()} is not a part or model`)
		return
	end
	local swing = instance:GetAttribute("SwingDegrees")
	local swingDegrees = if type(swing) == "number" then swing else nil
	local wheel = instance:FindFirstChild(WHEEL_NAME)
	local door: Door = {
		instance = instance,
		closed = instance:GetPivot(),
		width = getWidth(instance),
		swingDegrees = swingDegrees,
		wheel = if swingDegrees and wheel and wheel:IsA("BasePart") then wheel else nil,
		wheelOffset = CFrame.identity,
		solids = {},
		isSolid = true,
	}
	if door.wheel then
		door.wheelOffset = door.closed:ToObjectSpace(door.wheel.CFrame)
	end
	local parts = instance:GetDescendants()
	table.insert(parts, instance)
	for _, part in parts do
		if part:IsA("BasePart") and part.CanCollide then
			table.insert(door.solids, part)
		end
	end
	doors[instance] = door
	VaultService.reset()
end

function VaultService.init()
	CollectionService:GetInstanceAddedSignal(DOOR_TAG):Connect(addDoor)
	CollectionService:GetInstanceRemovedSignal(DOOR_TAG):Connect(function(instance)
		doors[instance] = nil
	end)
	for _, door in CollectionService:GetTagged(DOOR_TAG) do
		addDoor(door)
	end
	VaultService.reset()

	RunService.Heartbeat:Connect(function(dt)
		local before = seconds
		if open then
			seconds += dt
		end
		for _, door in doors do
			if open and before < getWheelSeconds(door) + VaultConfig.OpenSeconds then
				setSolid(door, false)
				pose(door)
			elseif not door.isSolid and not isSomeoneInside(door) then
				setSolid(door, true)
			end
		end
	end)
end

return VaultService
