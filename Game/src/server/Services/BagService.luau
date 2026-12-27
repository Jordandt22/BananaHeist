--!strict
-- Bags of bananas: taken from the vault, carried on the back, dropped when knocked down, put in the
-- van. Everyone without a full one wears an empty one, which is only for show. The server keeps count;
-- clients read the player attribute "CarryingBag" and the workspace
-- attributes "BagsInVault" and "BagsInVan".
-- Pile: a part tagged "BananaPile". Bag models: ServerStorage.Props.BananaBag, else a
-- plain block, and EmptyBag, else no empty bag. A part "Strap" in them only shows while worn.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local Workspace = game:GetService("Workspace")

local BagConfig = require(ReplicatedStorage.Shared.Config.BagConfig)
local Pickups = require(script.Parent.Parent.Pickups)

local PILE_TAG = "BananaPile"
local PROMPT_NAME = "GrabBag"
local BESIDE_BODY = Vector3.new(3, 0, 0)
local BAG_SIZE = Vector3.new(1.8, 0.7, 1.3)
local TAIL_BONE = "Tail1"
local TAIL_TIP = CFrame.Angles(math.rad(-105), 0, 0)

local BagService = {}

local carrying: { [Player]: true } = {}
local worn: { [Player]: Model } = {} -- the bag on their back, full or empty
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

local function cloneProp(name: string): Model?
	local props = ServerStorage:FindFirstChild("Props")
	local template = props and props:FindFirstChild(name)
	return if template
			and template:IsA("Model")
			and template.PrimaryPart
		then template:Clone()
		else nil
end

local function createBag(): Model
	local real = cloneProp("BananaBag")
	if real then
		return real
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
	return not carrying[player] and Pickups.canReach(player, from, BagConfig.Reach)
end

-- Puts this bag on the player's back instead of the one they wear.
local function wear(player: Player, bag: Model?): boolean
	local old = worn[player]
	if old then
		old:Destroy()
		worn[player] = nil
	end
	local character = player.Character
	if not bag then
		return false
	elseif not (character and Pickups.wearOnBack(bag, character)) then
		bag:Destroy()
		return false
	end
	worn[player] = bag
	return true
end

local function wearEmpty(player: Player)
	local bag = cloneProp("EmptyBag")
	if bag then
		bag:SetAttribute("Cushion", true) -- see Ragdoll
	end
	wear(player, bag)
end

local function carry(player: Player): boolean
	local bag = createBag()
	bag.Name = "BananaBag"
	if not wear(player, bag) then
		wearEmpty(player)
		return false
	end
	carrying[player] = true
	player:SetAttribute("CarryingBag", true)
	return true
end

-- Takes the full bag off the player's back. False when there was none.
local function takeOff(player: Player): boolean
	if not carrying[player] then
		return false
	end
	carrying[player] = nil
	player:SetAttribute("CarryingBag", nil)
	wearEmpty(player)
	return true
end

local function putOnFloor(floor: Vector3)
	local bag = createBag()
	bag.Name = "DroppedBag"
	local strap = bag:FindFirstChild("Strap") -- shaped to a chest
	if strap then
		strap:Destroy()
	end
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
	return carrying[player] == true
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
	for player in table.clone(carrying) do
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

	local function onCharacter(player: Player, character: Model)
		character:WaitForChild("UpperTorso", 10)
		local tail = character:FindFirstChild(TAIL_BONE, true)
		if tail and tail:IsA("Bone") then
			tail.CFrame *= TAIL_TIP -- out of the bag's way
		end
		if player.Character == character and not carrying[player] then
			wearEmpty(player)
		end
	end
	local function onPlayer(player: Player)
		player.CharacterAdded:Connect(function(character)
			onCharacter(player, character)
		end)
		if player.Character then
			task.spawn(onCharacter, player, player.Character)
		end
	end
	Players.PlayerAdded:Connect(onPlayer)
	for _, player in Players:GetPlayers() do
		onPlayer(player)
	end
	Players.PlayerRemoving:Connect(function(player)
		worn[player] = nil
	end)
end

return BagService
