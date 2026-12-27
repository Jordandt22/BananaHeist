--!strict
-- What buying, wearing and taking off do to a player's save. Pure rules, checked by
-- tests/ShopRules.spec.luau. Each returns whether it was allowed, and changes nothing if not.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ShopConfig = require(ReplicatedStorage.Shared.Config.ShopConfig)
local SaveRules = require(script.Parent.Parent.Save.SaveRules)

type Data = SaveRules.Data

local ShopRules = {}

function ShopRules.find(id: unknown): (ShopConfig.Item?, ShopConfig.Slot?)
	for _, slot in ShopConfig.Slots do
		for _, item in slot.Items do
			if item.Id == id then
				return item, slot
			end
		end
	end
	return nil, nil
end

-- "Worn", "Owned", or nil when it is still for sale.
function ShopRules.getState(data: Data, id: string): string?
	local item, slot = ShopRules.find(id)
	if not (item and slot and data.Owned[id]) then
		return nil
	end
	return if slot.Worn and data.Worn[slot.Id] == id then "Worn" else "Owned"
end

-- Something to wear is put on at once.
function ShopRules.buy(data: Data, id: string): boolean
	local item, slot = ShopRules.find(id)
	if not (item and slot) or data.Owned[id] or data.Money < item.Price then
		return false
	end
	data.Money -= item.Price
	data.Owned[id] = true
	if slot.Worn then
		data.Worn[slot.Id] = id
	end
	return true
end

function ShopRules.wear(data: Data, id: string): boolean
	local _, slot = ShopRules.find(id)
	if not (slot and slot.Worn) or ShopRules.getState(data, id) ~= "Owned" then
		return false
	end
	data.Worn[slot.Id] = id
	return true
end

function ShopRules.takeOff(data: Data, id: string): boolean
	local _, slot = ShopRules.find(id)
	if not slot or ShopRules.getState(data, id) ~= "Worn" then
		return false
	end
	data.Worn[slot.Id] = nil
	return true
end

return ShopRules
