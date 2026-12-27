--!strict
-- Things that break during a heist and are whole again for the next one: every Model tagged "Breakable".
-- With the tag "Glass" too, a shot or a bullet breaks it. Whole glass stops that shot. Anything else only
-- breaks in a blast. A breakable inside another one breaks along with it.
-- A Model with a picture on it can have the attribute "ChunkColor" (Color3): the color of its chunks.
-- Clients draw the chunks from the remote "Broken": the biggest parts of each broken thing, and the
-- place that pushed them away.
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local Workspace = game:GetService("Workspace")

local Aim = require(ReplicatedStorage.Shared.Aim)
local BreakConfig = require(ReplicatedStorage.Shared.Config.BreakConfig)
local Chunks = require(ReplicatedStorage.Shared.Chunks)
local Detection = require(ReplicatedStorage.Shared.Detection)
local Pickups = require(script.Parent.Parent.Pickups)
local Ragdoll = require(script.Parent.Parent.Ragdoll)

local BREAK_TAG = "Breakable"
local GLASS_TAG = "Glass"

type Part = {
	cframe: CFrame,
	size: Vector3,
	color: Color3,
	material: Enum.Material,
	transparency: number,
}

local BreakService = {}

local broken: { { model: Model, parent: Instance } } = {}
local remote = Instance.new("RemoteEvent")
remote.Name = "Broken"
local store = Instance.new("Folder")
store.Name = "BrokenThings"

-- What clients need to know, because the Model itself is gone when they hear of it.
local function describe(model: Model): { Part }
	local color = model:GetAttribute("ChunkColor")
	local parts: { Part } = {}
	for _, part in model:GetDescendants() do
		if part:IsA("BasePart") and part.Transparency < 1 then
			table.insert(parts, {
				cframe = part.CFrame,
				size = part.Size,
				color = if typeof(color) == "Color3" then color else part.Color,
				material = part.Material,
				transparency = part.Transparency,
			})
		end
	end
	table.sort(parts, function(a, b)
		return Chunks.getFace(a.size) > Chunks.getFace(b.size)
	end)
	return table.move(parts, 1, math.min(#parts, BreakConfig.MostParts), 1, {})
end

-- Breaks these things in one go; the chunks fly away from `push`. What is broken already stays so.
local function shatter(models: { Model }, push: Vector3)
	local things: { { Part } } = {}
	for _, model in models do
		local parent = model.Parent
		if parent and model:IsDescendantOf(Workspace) then
			table.insert(things, describe(model))
			table.insert(broken, { model = model, parent = parent })
			model.Parent = store
		end
	end
	if #things > 0 then
		remote:FireAllClients(things, push)
		Pickups.settle()
		Ragdoll.settle()
	end
end

-- The whole glass a shot hit, if any.
function BreakService.findGlass(hit: Instance?): Model?
	local glass = Aim.findTagged(hit, GLASS_TAG)
	return if glass and glass:HasTag(BREAK_TAG) then glass else nil
end

-- Breaks glass where a shot from `from` ended.
function BreakService.shoot(glass: Model, from: Vector3, ending: Vector3)
	local path = ending - from
	local back = if path.Magnitude > 1e-3 then path.Unit * BreakConfig.ShotPush else Vector3.zero
	shatter({ glass }, ending - back)
end

-- Breaks everything breakable that is partly within the radius, also behind walls.
function BreakService.blast(place: Vector3, radius: number)
	local reached: { [Instance]: boolean } = {}
	for _, model in CollectionService:GetTagged(BREAK_TAG) do
		if model:IsA("Model") and model:IsDescendantOf(Workspace) then
			local cframe, size = model:GetBoundingBox()
			if Detection.distanceToBox(cframe, size, place) <= radius then
				reached[model] = true
			end
		end
	end
	local models: { Model } = {}
	for model in reached do
		local around = Aim.findTagged(model.Parent, BREAK_TAG)
		if not (around and reached[around]) then
			table.insert(models, model :: Model)
		end
	end
	shatter(models, place)
end

-- Everything whole again.
function BreakService.reset()
	for _, each in broken do
		each.model.Parent = each.parent
	end
	table.clear(broken)
end

function BreakService.init()
	store.Parent = ServerStorage
	remote.Parent = ReplicatedStorage
end

return BreakService
