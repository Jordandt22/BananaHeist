--!strict
-- What breaking looks and sounds like: the biggest parts of a broken thing fall into chunks that fly
-- off, land and shrink away. Only for show; the server takes the thing itself away. The sounds are
-- stand-ins.
local Debris = game:GetService("Debris")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local BreakConfig = require(ReplicatedStorage.Shared.Config.BreakConfig)
local Chunks = require(ReplicatedStorage.Shared.Chunks)

local CHUNK_GROUP = "Down" -- touches only the map (server/Bodies)
local GLASS_SOUND = "rbxasset://sounds/Glassbreak.wav"
local RUBBLE_SOUND = "rbxasset://sounds/impact_explosion_03.mp3"
local SOUND_SECONDS = 4
local SHRINK = TweenInfo.new(0.4, Enum.EasingStyle.Quad, Enum.EasingDirection.In)

type Part = { -- as server/Services/BreakService sends it
	cframe: CFrame,
	size: Vector3,
	color: Color3,
	material: Enum.Material,
	transparency: number,
}

local BreakController = {}

local random = Random.new()
local flying = 0

local function playSound(place: Vector3, id: string)
	local spot = Instance.new("Attachment")
	spot.WorldPosition = place
	spot.Parent = Workspace.Terrain
	local sound = Instance.new("Sound")
	sound.SoundId = id
	sound.RollOffMaxDistance = BreakConfig.ShownWithin
	sound.Parent = spot
	sound:Play()
	Debris:AddItem(spot, SOUND_SECONDS)
end

local function throw(part: Part, place: CFrame, size: Vector3, push: Vector3)
	local chunk = Instance.new("Part")
	chunk.Name = "Chunk"
	chunk.Size = size
	chunk.CFrame = place
	chunk.Color = part.color
	chunk.Material = part.material
	chunk.Transparency = part.transparency
	chunk.CollisionGroup = CHUNK_GROUP
	chunk.CanQuery = false
	chunk.CanTouch = false
	chunk.CastShadow = false
	chunk.Parent = Workspace

	local away = place.Position - push
	away = if away.Magnitude > 0.1 then away.Unit else Vector3.yAxis
	chunk.AssemblyLinearVelocity = (away + random:NextUnitVector() * 0.4)
		* BreakConfig.ChunkSpeed
		* random:NextNumber(0.4, 1)
	chunk.AssemblyAngularVelocity = random:NextUnitVector() * random:NextNumber(2, 10)

	flying += 1
	task.delay(BreakConfig.ChunkSeconds * random:NextNumber(0.7, 1), function()
		local shrinking = TweenService:Create(chunk, SHRINK, { Size = Vector3.one * 0.05 })
		shrinking.Completed:Once(function()
			flying -= 1
			chunk:Destroy()
		end)
		shrinking:Play()
	end)
end

local function fallApart(part: Part, most: number, push: Vector3)
	local count = Chunks.divide(part.size, BreakConfig.ChunkSize, most)
	local cell = part.size / count
	for x = 1, count.X do
		for y = 1, count.Y do
			for z = 1, count.Z do
				local middle = (Vector3.new(x, y, z) - Vector3.one / 2) * cell - part.size / 2
				local size = cell * random:NextNumber(0.6, 0.95)
				throw(part, part.cframe * CFrame.new(middle), size, push)
			end
		end
	end
end

local function isNear(place: Vector3): boolean
	local camera = Workspace.CurrentCamera
	return camera ~= nil and (place - camera.CFrame.Position).Magnitude <= BreakConfig.ShownWithin
end

local function show(things: { { Part } }, push: Vector3)
	if not isNear(push) then
		return
	end
	local parts: { Part } = {}
	local faces: { number } = {}
	local hasGlass, hasRubble = false, false
	for _, thing in things do
		for index, part in thing do
			table.insert(parts, part)
			table.insert(faces, Chunks.getFace(part.size))
			if index == 1 then -- the biggest
				hasGlass = hasGlass or part.transparency > 0
				hasRubble = hasRubble or part.transparency == 0
			end
		end
	end
	if hasGlass then
		playSound(push, GLASS_SOUND)
	end
	if hasRubble then
		playSound(push, RUBBLE_SOUND)
	end
	local most = math.min(BreakConfig.MostChunks * #things, BreakConfig.MostFlying - flying)
	for index, share in Chunks.share(faces, most) do
		if flying < BreakConfig.MostFlying then
			fallApart(parts[index], share, push)
		end
	end
end

function BreakController.init()
	local remote = ReplicatedStorage:WaitForChild("Broken") :: RemoteEvent
	remote.OnClientEvent:Connect(show)
end

return BreakController
