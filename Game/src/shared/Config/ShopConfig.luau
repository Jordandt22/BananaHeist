--!strict
-- What the shop sells, in the order it is shown. The creator chose the items and prices; the prices are
-- starting values, to tune by playing.
-- The Ids of slots and items are in everyone's save: never rename one. New items can be added anywhere.
export type Item = { Id: string, Name: string, Price: number }
export type Slot = {
	Id: string,
	Name: string,
	Worn: boolean, -- one of its items can be worn; otherwise they are only owned
	Items: { Item },
}

local slots: { Slot } = {
	{
		Id = "Hat",
		Name = "Hat",
		Worn = true,
		Items = {
			{ Id = "Fedora", Name = "Fedora", Price = 300 },
			{ Id = "TopHat", Name = "Top hat", Price = 300 },
			{ Id = "PropellerCap", Name = "Propeller cap", Price = 300 },
		},
	},
	{
		Id = "Eyes",
		Name = "Eyes",
		Worn = true,
		Items = { { Id = "Sunglasses", Name = "Sunglasses", Price = 200 } },
	},
	{
		Id = "Face",
		Name = "Face",
		Worn = true,
		Items = { { Id = "FakeMoustache", Name = "Fake moustache", Price = 150 } },
	},
	{
		Id = "Neck",
		Name = "Neck",
		Worn = true,
		Items = {
			{ Id = "GoldChain", Name = "Gold chain", Price = 250 },
			{ Id = "BowTie", Name = "Bow tie", Price = 250 },
		},
	},
	{
		Id = "Feet",
		Name = "Feet",
		Worn = true,
		Items = {
			{ Id = "Boots", Name = "Boots", Price = 250 },
			{ Id = "Sneakers", Name = "Sneakers", Price = 250 },
		},
	},
	{
		Id = "Gear",
		Name = "Gear",
		Worn = false,
		Items = { { Id = "BananaBazooka", Name = "Banana bazooka", Price = 1500 } },
	},
}

-- The creator moved the gun skins to version 5. Until this is true nobody sees, buys or wears one, and
-- whoever has one saved keeps it.
local SELLS_GUN_SKINS: boolean = false
local gunSkins: Slot = {
	Id = "GunSkin",
	Name = "Banana gun",
	Worn = true,
	Items = {
		{ Id = "GoldGun", Name = "Gold", Price = 500 },
		{ Id = "GreenGun", Name = "Green", Price = 500 },
		{ Id = "OverripeGun", Name = "Overripe", Price = 500 },
	},
}
if SELLS_GUN_SKINS then
	table.insert(slots, #slots, gunSkins) -- before the gear
end

return table.freeze({ Slots = slots })
