--!strict
-- The shop: buys items with Banana Bucks, and dresses everyone in what they wear. Open in the
-- menu and while the crew gathers. What is for sale is in ShopConfig, how it looks in shared/Cosmetics.
-- Players ask through the remotes "BuyItem" (item Id) and "WearItem" (item Id, true to wear it or false
-- to take it off).
-- Clients read one player attribute for each item, "Item_" and its Id: "Owned", "Worn", or empty when it
-- is still for sale.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Cosmetics = require(ReplicatedStorage.Shared.Cosmetics)
local ShopConfig = require(ReplicatedStorage.Shared.Config.ShopConfig)
local MoneyService = require(script.Parent.MoneyService)
local SaveRules = require(script.Parent.Parent.Save.SaveRules)
local SaveService = require(script.Parent.Parent.Save.SaveService)
local ShopRules = require(script.Parent.ShopRules)

local GUN_SLOT = "GunSkin" -- on the gun, not on the body
local CHANGE_SECONDS = 0.15 -- requests closer together than this are ignored

local OPEN_STATES = { Menu = true, Gathering = true } -- of the heist

local changed = Instance.new("BindableEvent")

local ShopService = {
	Changed = changed.Event, -- (player): they may own or wear something else now
}

local nextChangeAt: { [Player]: number } = {}

-- The item worn in a slot, or nil.
function ShopService.getWorn(player: Player, slotId: string): string?
	local data = SaveService.get(player)
	local id = data and data.Worn[slotId]
	return if data and id and ShopRules.getState(data, id) == "Worn" then id else nil
end

function ShopService.owns(player: Player, id: string): boolean
	local data = SaveService.get(player)
	return data ~= nil and ShopRules.getState(data, id) ~= nil
end

local function dress(player: Player)
	local character = player.Character
	if not character then
		return
	end
	local ids: { string } = {}
	for _, slot in ShopConfig.Slots do
		local id = ShopService.getWorn(player, slot.Id)
		if id and slot.Id ~= GUN_SLOT then
			table.insert(ids, id)
		end
	end
	Cosmetics.wear(character, ids)
end

local function show(player: Player)
	local data = SaveService.get(player)
	for _, slot in ShopConfig.Slots do
		for _, item in slot.Items do
			local state = if data then ShopRules.getState(data, item.Id) else nil
			player:SetAttribute("Item_" .. item.Id, state)
		end
	end
	MoneyService.show(player)
	dress(player)
	changed:Fire(player)
end

-- Does one of the ShopRules for a player, if the shop is open to them.
local function try(player: Player, id: unknown, rule: (SaveRules.Data, string) -> boolean): boolean
	local now = os.clock()
	if
		type(id) ~= "string"
		or now < (nextChangeAt[player] or 0)
		or not OPEN_STATES[Workspace:GetAttribute("HeistState")]
		or not SaveService.get(player)
	then
		return false
	end
	nextChangeAt[player] = now + CHANGE_SECONDS
	local done = false
	SaveService.change(player, function(data)
		done = rule(data, id)
	end)
	if done then
		show(player)
	end
	return done
end

-- For testing: a save as new.
function ShopService.startOver(player: Player)
	if SaveService.get(player) then
		SaveService.change(player, function(data)
			local new = SaveRules.newData()
			data.Money, data.Owned, data.Worn = new.Money, new.Owned, new.Worn
		end)
		show(player)
	end
end

function ShopService.init()
	local buyRemote = Instance.new("RemoteEvent")
	buyRemote.Name = "BuyItem"
	buyRemote.OnServerEvent:Connect(function(player, id: unknown)
		if try(player, id, ShopRules.buy) then
			SaveService.saveSoon(player)
		end
	end)
	buyRemote.Parent = ReplicatedStorage

	local wearRemote = Instance.new("RemoteEvent")
	wearRemote.Name = "WearItem"
	wearRemote.OnServerEvent:Connect(function(player, id: unknown, on: unknown)
		if type(on) == "boolean" then
			try(player, id, if on then ShopRules.wear else ShopRules.takeOff)
		end
	end)
	wearRemote.Parent = ReplicatedStorage

	local function onPlayer(player: Player)
		player.CharacterAdded:Connect(function()
			dress(player)
		end)
		player:GetAttributeChangedSignal("SaveState"):Connect(function()
			show(player)
		end)
		show(player)
	end
	Players.PlayerAdded:Connect(onPlayer)
	for _, player in Players:GetPlayers() do
		onPlayer(player)
	end
	Players.PlayerRemoving:Connect(function(player)
		nextChangeAt[player] = nil
	end)
end

return ShopService
