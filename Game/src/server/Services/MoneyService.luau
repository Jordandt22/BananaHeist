--!strict
-- Banana Bucks. When the van gets away, everyone in the crew earns the same for each bag in it, also who
-- was left behind. A lost heist pays nothing.
-- Clients read the player attributes "Money" (empty while loading, or when nothing is saved) and
-- "Earned" (what the last heist paid, until the crew gathers again; empty when nothing is saved).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local MoneyConfig = require(ReplicatedStorage.Shared.Config.MoneyConfig)
local SaveService = require(script.Parent.Parent.Save.SaveService)

local MoneyService = {}

local function isAmount(amount: number): boolean
	return amount == math.floor(amount) and amount > 0 and amount < math.huge
end

-- After a change of the save by someone else.
function MoneyService.show(player: Player)
	local data = SaveService.get(player)
	player:SetAttribute("Money", if data then data.Money else nil)
end

-- Paid as soon as the player's save has loaded. Returns false when nothing is saved for this player.
function MoneyService.add(player: Player, amount: number): boolean
	assert(isAmount(amount), "not an amount of money")
	local paid = SaveService.change(player, function(data)
		data.Money = math.min(data.Money + amount, MoneyConfig.Most)
	end)
	SaveService.saveSoon(player)
	MoneyService.show(player)
	return paid
end

-- The van got away with this many bags.
function MoneyService.payCrew(bags: number)
	local pay = bags * MoneyConfig.BagPay
	if pay <= 0 then
		return
	end
	for _, player in Players:GetPlayers() do
		player:SetAttribute("Earned", if MoneyService.add(player, pay) then pay else nil)
	end
end

function MoneyService.reset()
	for _, player in Players:GetPlayers() do
		player:SetAttribute("Earned", nil)
	end
end

function MoneyService.init()
	local function onPlayer(player: Player)
		player:GetAttributeChangedSignal("SaveState"):Connect(function()
			MoneyService.show(player)
		end)
		MoneyService.show(player)
	end
	Players.PlayerAdded:Connect(onPlayer)
	for _, player in Players:GetPlayers() do
		onPlayer(player)
	end
end

return MoneyService
