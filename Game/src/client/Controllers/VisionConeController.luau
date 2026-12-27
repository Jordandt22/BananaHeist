--!strict
-- Shows on the floor what nearby guards can see, cut off where a wall is in the way. It uses the same
-- numbers as the server, and gets shorter while you crouch, because guards then notice you from less far.
-- The look is a stand-in.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Detection = require(ReplicatedStorage.Shared.Detection)
local DetectionConfig = require(ReplicatedStorage.Shared.Config.DetectionConfig)
local VisionConeConfig = require(ReplicatedStorage.Shared.Config.VisionConeConfig)

local GUARD_TAG = "Guard"
local SEEN_THROUGH_TAGS = { GUARD_TAG, "Civilian", "SuspiciousZone", "Glass" } -- as on the server
local SLICES = 40
local START = 1.5 -- studs in front of the guard
local ABOVE_FLOOR = 0.12
local PLAYER_HEIGHT = 2.5 -- where on a player the guard looks
local REFRESH_SECONDS = 0.5 -- for the list of people to look through

type Slice = { beam: Beam, direction: Vector3, ending: Attachment }
type Look = { color: Color3, transparency: number, brightness: number } -- at the guard's feet
type Cone = { base: Part, slices: { Slice }, look: Look?, fade: number } -- as drawn last

local VisionConeController = {}

local HALF_SLICE = math.rad(DetectionConfig.SightHalfAngleDegrees) / SLICES

local cones: { [Instance]: Cone } = {}
local sight = RaycastParams.new()
sight.FilterType = Enum.RaycastFilterType.Exclude

local function getWidth(distance: number): number
	return 2 * distance * math.tan(HALF_SLICE)
end

local function createCone(): Cone
	local base = Instance.new("Part")
	base.Name = "VisionCone"
	base.Size = Vector3.one * 0.1
	base.Transparency = 1
	base.Anchored = true
	base.CanCollide = false
	base.CanQuery = false
	base.CanTouch = false

	local slices: { Slice } = {}
	for index = 1, SLICES do
		local angle = (2 * index - 1 - SLICES) * HALF_SLICE
		local direction = CFrame.Angles(0, angle, 0).LookVector
		local rotation = CFrame.fromMatrix(Vector3.zero, direction, direction:Cross(Vector3.yAxis)) -- flat
		local start = Instance.new("Attachment")
		start.CFrame = rotation + direction * START
		start.Parent = base
		local ending = Instance.new("Attachment")
		ending.CFrame = rotation + direction * START
		ending.Parent = base

		local beam = Instance.new("Beam")
		beam.Attachment0 = start
		beam.Attachment1 = ending
		beam.Segments = 1
		beam.Width0 = getWidth(START)
		beam.LightInfluence = 0
		beam.Parent = base
		table.insert(slices, { beam = beam, direction = direction, ending = ending })
	end
	base.Parent = Workspace
	return { base = base, slices = slices, look = nil, fade = -1 }
end

local function removeCone(guard: Instance)
	local cone = cones[guard]
	if cone then
		cones[guard] = nil
		cone.base:Destroy()
	end
end

local function getLook(guard: Model): Look
	local chasing = guard:GetAttribute("GuardState") == "Chase"
	local warning = guard:GetAttribute("Warning")
	local share = if chasing then 1 elseif type(warning) == "number" then warning else 0
	local tint = math.min(share / VisionConeConfig.NoticingFrom, 1)
	return {
		color = if chasing
			then VisionConeConfig.ChaseColor
			else VisionConeConfig.CalmColor:Lerp(VisionConeConfig.NoticingColor, tint),
		transparency = math.lerp(
			VisionConeConfig.CalmTransparency,
			VisionConeConfig.NoticingTransparency,
			share
		),
		brightness = math.lerp(
			VisionConeConfig.CalmBrightness,
			VisionConeConfig.NoticingBrightness,
			tint
		),
	}
end

-- `fade` is 0 (fully shown) to 1 (gone).
local function draw(
	cone: Cone,
	eye: Vector3,
	floor: CFrame,
	range: number,
	look: Look,
	fade: number
)
	cone.base.CFrame = floor
	local old = cone.look
	local changed = old == nil
		or look.color ~= old.color
		or look.transparency ~= old.transparency
		or fade ~= cone.fade
	cone.look, cone.fade = look, fade
	for _, slice in cone.slices do
		local far = floor:PointToWorldSpace(slice.direction * range + Vector3.yAxis * PLAYER_HEIGHT)
		local hit = Workspace:Raycast(eye, far - eye, sight)
		local length = range
		if hit then
			local offset = hit.Position - eye
			length = math.max(Vector3.new(offset.X, 0, offset.Z).Magnitude, START)
		end
		slice.ending.Position = slice.direction * length
		slice.beam.Width1 = getWidth(length)
		if changed then
			slice.beam.Color = ColorSequence.new(look.color)
			slice.beam.Brightness = look.brightness
			slice.beam.Transparency = NumberSequence.new(
				math.lerp(look.transparency, 1, fade),
				math.lerp(VisionConeConfig.EdgeTransparency, 1, fade)
			)
		end
	end
end

local function update(guard: Model, viewer: BasePart, crouching: boolean)
	local head = guard:FindFirstChild("Head")
	local root = guard:FindFirstChild("HumanoidRootPart")
	local humanoid = guard:FindFirstChildOfClass("Humanoid")
	local state = guard:GetAttribute("GuardState")
	if
		not (head and head:IsA("BasePart") and root and root:IsA("BasePart") and humanoid)
		or state == "Down"
	then
		removeCone(guard)
		return
	end
	local distance = (root.Position - viewer.Position).Magnitude
	if distance >= VisionConeConfig.ShowRange then
		removeCone(guard)
		return
	end
	local cone = cones[guard]
	if not cone then
		cone = createCone()
		cones[guard] = cone
	end
	local spotted = state == "Chase" or state == "Search"
	local range = Detection.getSightRange(
		crouching,
		spotted,
		DetectionConfig.SightRange,
		DetectionConfig.CrouchRangeFactor
	)
	local _, yaw = root.CFrame:ToOrientation()
	local height = root.Size.Y / 2 + humanoid.HipHeight - ABOVE_FLOOR
	local floor = CFrame.new(root.Position - Vector3.yAxis * height) * CFrame.Angles(0, yaw, 0)
	local fadeStart = VisionConeConfig.ShowRange - VisionConeConfig.FadeRange
	local fade = math.clamp((distance - fadeStart) / VisionConeConfig.FadeRange, 0, 1)
	draw(cone, head.Position, floor, range, getLook(guard), math.round(fade * 20) / 20)
end

local function refreshSight()
	local people: { Instance } = {}
	for _, player in Players:GetPlayers() do
		if player.Character then
			table.insert(people, player.Character)
		end
	end
	for _, tag in SEEN_THROUGH_TAGS do
		for _, person in CollectionService:GetTagged(tag) do
			table.insert(people, person)
		end
	end
	sight.FilterDescendantsInstances = people
end

function VisionConeController.init()
	local player = Players.LocalPlayer
	local refreshLeft = 0
	CollectionService:GetInstanceRemovedSignal(GUARD_TAG):Connect(removeCone)
	RunService.PreRender:Connect(function(dt)
		refreshLeft -= dt
		if refreshLeft <= 0 then
			refreshLeft = REFRESH_SECONDS
			refreshSight()
		end
		local character = player.Character
		local viewer = character and character:FindFirstChild("HumanoidRootPart")
		local crouching = player:GetAttribute("Crouching") == true
		for _, guard in CollectionService:GetTagged(GUARD_TAG) do
			if viewer and viewer:IsA("BasePart") and guard:IsA("Model") then
				update(guard, viewer, crouching)
			else
				removeCone(guard)
			end
		end
	end)
end

return VisionConeController
