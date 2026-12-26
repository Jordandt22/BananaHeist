--!strict
-- The keycard: on the manager's back, stolen from behind, used up at the reader to open the vault.
-- Dropped when its holder is knocked down, dies or leaves.
-- Reader: a part tagged "KeycardReader". Card model: ServerStorage.Props.Keycard, else a gold block.
-- Clients read the workspace attributes "KeycardPlace" and "KeycardHolder" (a display name), and the
-- player attribute "HasKeycard".
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local Workspace = game:GetService("Workspace")

local Detection = require(ReplicatedStorage.Shared.Detection)
local KeycardConfig = require(ReplicatedStorage.Shared.Config.KeycardConfig)
local Characters = require(script.Parent.Parent.Characters)
local Pickups = require(script.Parent.Parent.Pickups)
local ManagerService = require(script.Parent.ManagerService)
local VaultService = require(script.Parent.VaultService)

export type Place = "Nowhere" | "Manager" | "Player" | "Floor" | "Used"

local READER_TAG = "KeycardReader"
local BESIDE_BODY = Vector3.new(-3, 0, 0) -- the bag drops on the other side
local CARD_SIZE = Vector3.new(1, 0.7, 0.1)
local GOLD = Color3.fromRGB(255, 200, 40)
local LOCKED_COLOR = Color3.fromRGB(220, 40, 40)
local OPEN_COLOR = Color3.fromRGB(60, 200, 80)

local KeycardService = {}

local manager: Model? = nil
local card: Model? = nil -- the one in sight, on the manager or on the floor
local holder: Player? = nil

local function setPlace(place: Place, player: Player?)
	if holder and holder ~= player then
		holder:SetAttribute("HasKeycard", nil)
	end
	holder = player
	if player then
		player:SetAttribute("HasKeycard", true)
	end
	Workspace:SetAttribute("KeycardPlace", place)
	Workspace:SetAttribute("KeycardHolder", if player then player.DisplayName else nil)
end

local function removeCard()
	if card then
		card:Destroy()
		card = nil
	end
end

local function createCard(): Model
	local props = ServerStorage:FindFirstChild("Props")
	local template = props and props:FindFirstChild("Keycard")
	if template and template:IsA("Model") and template.PrimaryPart then
		return template:Clone()
	end
	local part = Instance.new("Part")
	part.Name = "Card"
	part.Size = CARD_SIZE
	part.Color = GOLD
	part.Material = Enum.Material.Neon -- small, so it has to stand out
	local model = Instance.new("Model")
	part.Parent = model
	model.PrimaryPart = part
	model:SetAttribute("Placeholder", true)
	return model
end

local function take(player: Player)
	removeCard()
	setPlace("Player", player)
end

local function isBehindManager(player: Player): boolean
	local _, managerRoot = Characters.getParts(manager)
	local _, root = Characters.getParts(player.Character)
	return managerRoot ~= nil
		and root ~= nil
		and Detection.isBehind(
			managerRoot.CFrame,
			root.Position,
			KeycardConfig.BehindHalfAngleDegrees
		)
end

local function giveToManager()
	removeCard()
	local newCard = createCard()
	newCard.Name = "Keycard"
	if not (manager and Pickups.wearOnBack(newCard, manager)) then
		newCard:Destroy()
		setPlace("Nowhere")
		return
	end
	card = newCard
	setPlace("Manager")

	local owner = manager
	local handle = newCard.PrimaryPart :: BasePart
	local prompt = Pickups.addPrompt(handle, {
		name = "StealKeycard", -- KeycardPromptController shows it only from behind
		action = "Steal",
		object = "Keycard",
		seconds = KeycardConfig.StealSeconds,
		reach = KeycardConfig.StealReach,
	})
	prompt.Triggered:Connect(function(player)
		if
			card == newCard
			and Pickups.canReach(player, handle.Position, KeycardConfig.StealReach)
			and isBehindManager(player)
			and Pickups.hasClearLine(player, handle.Position, owner)
		then
			take(player)
		end
	end)
end

local function putOnFloor(floor: Vector3)
	removeCard()
	local newCard = createCard()
	newCard.Name = "DroppedKeycard"
	Pickups.putOnFloor(newCard, floor)
	card = newCard
	setPlace("Floor")

	local handle = newCard.PrimaryPart :: BasePart
	local prompt = Pickups.addPrompt(handle, {
		name = "TakeKeycard",
		action = "Pick up",
		object = "Keycard",
		seconds = KeycardConfig.PickUpSeconds,
		reach = KeycardConfig.Reach,
	})
	prompt.Triggered:Connect(function(player)
		if card == newCard and Pickups.canReach(player, handle.Position, KeycardConfig.Reach) then
			take(player)
		end
	end)
end

-- Drops the card beside its holder. One lost off the map goes back to the manager.
function KeycardService.drop(player: Player)
	if holder ~= player then
		return
	end
	local floor = Pickups.findFloorBeside(player, BESIDE_BODY)
	if floor then
		putOnFloor(floor)
	else
		giveToManager()
	end
end

-- For testing: the card from wherever it is, or drop it.
function KeycardService.toggle(player: Player)
	if holder == player then
		KeycardService.drop(player)
	elseif not VaultService.isOpen() then
		take(player)
	end
end

-- Back on the manager, with the vault shut (a new heist).
function KeycardService.reset()
	VaultService.reset()
	ManagerService.reset()
	giveToManager()
end

local function addReader(reader: Instance)
	if not reader:IsA("BasePart") then
		warn(`KeycardReader {reader:GetFullName()} is not a part`)
		return
	end
	local prompt = Pickups.addPrompt(reader, {
		name = "UseKeycard", -- KeycardPromptController shows it only to the holder
		action = "Use keycard",
		object = "Vault",
		seconds = KeycardConfig.UseSeconds,
		reach = KeycardConfig.Reach,
	})
	prompt.Triggered:Connect(function(player)
		if
			holder == player
			and not VaultService.isOpen()
			and Pickups.canReach(player, reader.Position, KeycardConfig.Reach)
			and Pickups.hasClearLine(player, reader.Position, reader)
		then
			setPlace("Used")
			VaultService.open()
		end
	end)
	local function showLock()
		reader.Color = if VaultService.isOpen() then OPEN_COLOR else LOCKED_COLOR
	end
	Workspace:GetAttributeChangedSignal("VaultOpen"):Connect(showLock)
	showLock()
end

function KeycardService.init()
	VaultService.init()
	setPlace("Nowhere")
	CollectionService:GetInstanceAddedSignal(READER_TAG):Connect(addReader)
	for _, reader in CollectionService:GetTagged(READER_TAG) do
		addReader(reader)
	end
	ManagerService.init(function(model)
		manager = model
		if Workspace:GetAttribute("KeycardPlace") == "Nowhere" then
			giveToManager()
		end
	end)
	Pickups.onLost(KeycardService.drop)
end

return KeycardService
