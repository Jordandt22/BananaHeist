--!strict
-- The health of a guard who has been hit, over their head: one block for each hit they can take, or
-- OUT. Only for guards who are near and in view, so it never shows where a guard is behind a wall.
-- Reads "Health" from models tagged "Guard".
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local GunConfig = require(ReplicatedStorage.Shared.Config.GunConfig)
local HealthConfig = require(ReplicatedStorage.Shared.Config.HealthConfig)
local Build = require(script.Parent.Build)
local Theme = require(script.Parent.Theme)
local WorldTag = require(script.Parent.WorldTag)

local GUARD_TAG = "Guard"
local RANGE = 60 -- studs
local HEIGHT = 1.8 -- studs above the middle of the head
local HEIGHT_OVER_MARK = 4.4 -- above the "?" or "!" (GuardIndicatorController)
local VIEW_SECONDS = 0.1 -- between looks at whether a wall is in the way
local MAX_BLOCKS = 8 -- more hits than this show as a plain bar
local BLOCK_SIZE = Vector2.new(9, 5)
local BAR_WIDTH = 60

type Entry = {
	guard: Model,
	head: BasePart?,
	tag: WorldTag.Tag,
	inView: boolean,
	connection: RBXScriptConnection,
}

local GuardTags = {}

local entries: { [Instance]: Entry } = {}
local hits = math.ceil(HealthConfig.GuardHealth / GunConfig.Damage)

local function getHealth(guard: Instance): number
	local health = guard:GetAttribute("Health")
	return if type(health) == "number" then health else HealthConfig.GuardHealth
end

-- Shows how much health is left. White, and red when the next hit is the last one.
local function createMeter(): (Frame, (health: number) -> ())
	if hits > MAX_BLOCKS then
		local fill = Build.make(
			"Frame",
			{ Name = "Fill", BorderSizePixel = 0 },
			{ Build.corner(2) }
		)
		local bar = Build.make("Frame", {
			Name = "Bar",
			BackgroundColor3 = Theme.Empty,
			BackgroundTransparency = Theme.EmptyTransparency,
			BorderSizePixel = 0,
			Size = UDim2.fromOffset(BAR_WIDTH, BLOCK_SIZE.Y),
		}, { Build.corner(2), fill })
		return bar,
			function(health)
				fill.Size = UDim2.fromScale(health / HealthConfig.GuardHealth, 1)
				fill.BackgroundColor3 = if health <= GunConfig.Damage
					then Theme.Danger
					else Theme.Text
			end
	end
	local meter, setColor = Build.blocks(Theme.Text, { count = hits, size = BLOCK_SIZE, gap = 2 })
	return meter.frame,
		function(health)
			setColor(if health <= GunConfig.Damage then Theme.Danger else Theme.Text)
			meter.set(math.ceil(health / GunConfig.Damage) / hits)
		end
end

local function add(gui: ScreenGui, guard: Instance)
	if entries[guard] or not guard:IsA("Model") then
		return
	end
	local meter, setHealth = createMeter()
	local out = Build.text({
		Name = "Out",
		FontFace = Theme.ExtraBold,
		Text = "OUT",
		TextColor3 = Theme.TextDim,
		TextSize = 12,
	})
	local tag = WorldTag.create(gui, "GuardHealth", { Build.padding(6, 4), meter, out })
	local function render()
		local health = getHealth(guard)
		out.Visible = health <= 0
		meter.Visible = health > 0
		setHealth(health)
	end
	entries[guard] = {
		guard = guard,
		head = nil,
		tag = tag,
		inView = false,
		connection = guard:GetAttributeChangedSignal("Health"):Connect(render),
	}
	render()
end

local function remove(guard: Instance)
	local entry = entries[guard]
	if entry then
		entries[guard] = nil
		entry.connection:Disconnect()
		WorldTag.destroy(entry.tag)
	end
end

local function findHead(entry: Entry): BasePart?
	local head = entry.head
	if head and head:IsDescendantOf(Workspace) then
		return head
	end
	local found = entry.guard:FindFirstChild("Head")
	entry.head = if found and found:IsA("BasePart") then found else nil
	return entry.head
end

-- Nothing but people between the camera and the head.
local function isInView(camera: Camera, head: BasePart): boolean
	local ignored: { Instance } = CollectionService:GetTagged(GUARD_TAG)
	for _, player in Players:GetPlayers() do
		if player.Character then
			table.insert(ignored, player.Character)
		end
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignored
	local from = camera.CFrame.Position
	return Workspace:Raycast(from, head.Position - from, params) == nil
end

local function getPoint(entry: Entry, camera: Camera, look: boolean): Vector3?
	if getHealth(entry.guard) >= HealthConfig.GuardHealth then
		return nil
	end
	local head = findHead(entry)
	if not head or (head.Position - camera.Focus.Position).Magnitude > RANGE then
		return nil
	end
	if look then
		entry.inView = isInView(camera, head)
	end
	if not entry.inView then
		return nil
	end
	local mark = head:FindFirstChild("Indicator")
	local marked = mark ~= nil and mark:IsA("BillboardGui") and mark.Enabled
	return head.Position + Vector3.yAxis * (if marked then HEIGHT_OVER_MARK else HEIGHT)
end

function GuardTags.mount(gui: ScreenGui)
	CollectionService:GetInstanceAddedSignal(GUARD_TAG):Connect(function(guard)
		add(gui, guard)
	end)
	CollectionService:GetInstanceRemovedSignal(GUARD_TAG):Connect(remove)
	for _, guard in CollectionService:GetTagged(GUARD_TAG) do
		add(gui, guard)
	end

	local lookedAt = 0
	RunService.RenderStepped:Connect(function()
		local camera = Workspace.CurrentCamera
		if not camera then
			return
		end
		local look = os.clock() - lookedAt >= VIEW_SECONDS
		if look then
			lookedAt = os.clock()
		end
		local playing = Workspace:GetAttribute("HeistState") == "Playing"
		for _, entry in entries do
			local point = if playing then getPoint(entry, camera, look) else nil
			WorldTag.follow(entry.tag, camera, point)
		end
	end)
end

return GuardTags
