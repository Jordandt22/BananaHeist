--!strict
-- Bags of bananas: taken from the vault, carried on the back, dropped when knocked down, put in the
-- van. The server keeps count; clients read the player attribute "CarryingBag" and the workspace
-- attributes "BagsInVault" and "BagsInVan".
-- Pile: a part tagged "BananaPile". Bag model: ServerStorage.Props.BananaBag, else a plain block.
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local Workspace = game:GetService("Workspace")

local BagConfig = require(ReplicatedStorage.Shared.Config.BagConfig)
local Pickups = require(script.Parent.Parent.Pickups)

local PILE_TAG = "BananaPile"
local PROMPT_NAME = "GrabBag"
local BESIDE_BODY = Vector3.new(3, 0, 0)
-- The most that fits between the monkey's head and its tail, with the tail tipped down.
local BAG_SIZE = Vector3.new(1.8, 0.7, 1.3)
local TAIL_BONE = "Tail1"
local TAIL_TIP = CFrame.Angles(math.rad(-60), 0, 0)

local BagService = {}

type Load = { bag: Model, tail: Bone?, tailRest: CFrame }

local carried: { [Player]: Load } = {}
local dropped: { [Model]: true } = {}
local inVault, inVan = 0, 0

local function setInVault(count: number)
	inVault = count
	Workspace:SetAttribute("BagsInVault", count)
	for _, pile in CollectionService:GetTagged(PILE_TAG) do
		local prompt = pile:FindFirstChild(PROMPT_NAME)
		if prompt and prompt:IsA("ProximityPrompt") then
			prompt.Enabled = count > 0
		end
	end
end

local function setInVan(count: number)
	inVan = count
	Workspace:SetAttribute("BagsInVan", count)
end

local function createBag(): Model
	local props = ServerStorage:FindFirstChild("Props")
	local template = props and props:FindFirstChild("BananaBag")
	if template and template:IsA("Model") and template.PrimaryPart then
		return template:Clone()
	end
	local part = Instance.new("Part")
	part.Name = "Bag"
	part.Size = BAG_SIZE
	part.Color = Color3.fromRGB(245, 205, 48)
	part.Material = Enum.Material.Fabric
	local bag = Instance.new("Model")
	part.Parent = bag
	bag.PrimaryPart = part
	bag:SetAttribute("Placeholder", true)
	return bag
end

local function addPrompt(parent: Instance, action: string, seconds: number): ProximityPrompt
	return Pickups.addPrompt(parent, {
		name = PROMPT_NAME,
		action = action,
		object = "Bananas",
		seconds = seconds,
		reach = BagConfig.Reach,
	})
end

local function canTake(player: Player, from: Vector3): boolean
	return carried[player] == nil and Pickups.canReach(player, from, BagConfig.Reach)
end

-- Puts a new bag on the player's back.
local function carry(player: Player)
	local character = player.Character
	local bag = createBag()
	bag.Name = "BananaBag"
	if not (character and Pickups.wearOnBack(bag, character)) then
		bag:Destroy()
		return false
	end

	local bone = character:FindFirstChild(TAIL_BONE, true)
	local tail = if bone and bone:IsA("Bone") then bone else nil
	local tailRest = if tail then tail.CFrame else CFrame.identity
	if tail then
		tail.CFrame = tailRest * TAIL_TIP -- out of the bag's way
	end
	carried[player] = { bag = bag, tail = tail, tailRest = tailRest }
	player:SetAttribute("CarryingBag", true)
	return true
end

-- Takes the bag off the player's back. False when there was none.
local function takeOff(player: Player): boolean
	local load = carried[player]
	if not load then
		return false
	end
	carried[player] = nil
	player:SetAttribute("CarryingBag", nil)
	load.bag:Destroy()
	if load.tail then
		load.tail.CFrame = load.tailRest
	end
	return true
end

local function putOnFloor(floor: Vector3)
	local bag = createBag()
	bag.Name = "DroppedBag"
	local handle = bag.PrimaryPart :: BasePart
	Pickups.putOnFloor(bag, floor)
	local prompt = addPrompt(handle, "Pick up", BagConfig.PickUpSeconds)
	prompt.Triggered:Connect(function(player)
		if dropped[bag] and canTake(player, handle.Position) and carry(player) then
			dropped[bag] = nil
			bag:Destroy()
		end
	end)
	dropped[bag] = true
end

function BagService.isCarrying(player: Player): boolean
	return carried[player] ~= nil
end

function BagService.countInVan(): number
	return inVan
end

-- Drops the bag beside the player. One lost off the map goes back to the vault.
function BagService.drop(player: Player)
	if not takeOff(player) then
		return
	end
	local floor = Pickups.findFloorBeside(player, BESIDE_BODY)
	if floor then
		putOnFloor(floor)
	else
		setInVault(inVault + 1)
	end
end

function BagService.putInVan(player: Player)
	if takeOff(player) then
		setInVan(inVan + 1)
	end
end

-- For testing: a bag from nowhere, or drop the one you have.
function BagService.toggle(player: Player)
	if BagService.isCarrying(player) then
		BagService.drop(player)
	else
		carry(player)
	end
end

-- A full vault, an empty van and no bags anywhere else (a new heist).
function BagService.reset()
	for player in carried do
		takeOff(player)
	end
	for bag in dropped do
		bag:Destroy()
	end
	table.clear(dropped)
	setInVan(0)
	setInVault(BagConfig.BagsInVault)
end

local function addPile(pile: Instance)
	if not pile:IsA("BasePart") then
		warn(`BananaPile {pile:GetFullName()} is not a part`)
		return
	end
	local prompt = addPrompt(pile, "Fill bag", BagConfig.GrabSeconds)
	prompt.Enabled = inVault > 0
	prompt.Triggered:Connect(function(player)
		if
			inVault > 0
			and canTake(player, pile.Position)
			and Pickups.hasClearLine(player, pile.Position, pile) -- not through the back wall
			and carry(player)
		then
			setInVault(inVault - 1)
		end
	end)
end

function BagService.init()
	BagService.reset()
	CollectionService:GetInstanceAddedSignal(PILE_TAG):Connect(addPile)
	for _, pile in CollectionService:GetTagged(PILE_TAG) do
		addPile(pile)
	end

	Pickups.onLost(BagService.drop)
end

return BagService
