--!strict
-- Spec for server/Services/ShopRules and what ShopConfig sells. Run the whole file through execute_luau
-- (Edit).
local Server = game:GetService("ServerScriptService").Server
local ShopRules = require(Server.Services.ShopRules) :: any
local ShopConfig = require(game:GetService("ReplicatedStorage").Shared.Config.ShopConfig) :: any

local passed, failures = 0, {}
local function test(name: string, actual: any, expected: any)
	if actual == expected then
		passed += 1
	else
		table.insert(failures, `{name}: expected {expected}, got {actual}`)
	end
end
local function newData(money: number): any
	return { Money = money, Owned = {}, Worn = {} }
end

local seen = {}
for _, slot in ShopConfig.Slots do
	for _, item in slot.Items do
		test(`{item.Id} is there once`, seen[item.Id], nil)
		test(`{item.Id} has a price`, item.Price > 0 and item.Price % 1 == 0, true)
		seen[item.Id] = true
	end
end

local data = newData(700)
test("a hat can be bought", ShopRules.buy(data, "Fedora"), true)
test("it costs its price", data.Money, 400)
test("and is worn at once", ShopRules.getState(data, "Fedora"), "Worn")
test("nobody buys it twice", ShopRules.buy(data, "Fedora"), false)
test("which costs nothing", data.Money, 400)
test("another hat can be bought", ShopRules.buy(data, "TopHat"), true)
test("it replaces the first", ShopRules.getState(data, "Fedora"), "Owned")
test("and is worn", ShopRules.getState(data, "TopHat"), "Worn")
test("too little money buys nothing", ShopRules.buy(data, "Sunglasses"), false)
test("and gives nothing", ShopRules.getState(data, "Sunglasses"), nil)
test("the money stays", data.Money, 100)

test("an owned hat can be worn", ShopRules.wear(data, "Fedora"), true)
test("instead of the other", ShopRules.getState(data, "TopHat"), "Owned")
test("not twice", ShopRules.wear(data, "Fedora"), false)
test("one that is not worn does not come off", ShopRules.takeOff(data, "TopHat"), false)
test("a worn one does", ShopRules.takeOff(data, "Fedora"), true)
test("and stays owned", ShopRules.getState(data, "Fedora"), "Owned")
test("nothing is worn without buying", ShopRules.wear(data, "BowTie"), false)

local rich = newData(300)
test("exactly enough is enough", ShopRules.buy(rich, "Fedora"), true)
test("down to nothing", rich.Money, 0)
rich.Money = 1500
if ShopRules.find("BananaBazooka") then
	test("gear can be bought", ShopRules.buy(rich, "BananaBazooka"), true)
	test("gear is only owned", ShopRules.getState(rich, "BananaBazooka"), "Owned")
	test("and cannot be worn", ShopRules.wear(rich, "BananaBazooka"), false)
else
	test("gear is not for sale yet", ShopRules.buy(rich, "BananaBazooka"), false)
	test("and costs nothing", rich.Money, 1500)
end

local odd = newData(9999)
test("an unknown item is not sold", ShopRules.buy(odd, "Crown"), false)
odd.Owned.Crown, odd.Worn.Hat = true, "Crown"
test("one that is no longer sold is not shown", ShopRules.getState(odd, "Crown"), nil)
odd.Worn.Hat = "Fedora"
test("nor one that is worn but not owned", ShopRules.getState(odd, "Fedora"), nil)

if not ShopRules.find("GoldGun") then
	local kept = newData(2000)
	kept.Owned.GoldGun, kept.Worn.GunSkin = true, "GoldGun"
	test("a gun skin is not for sale", ShopRules.buy(kept, "GreenGun"), false)
	test("which costs nothing", kept.Money, 2000)
	test("a saved one is not worn", ShopRules.getState(kept, "GoldGun"), nil)
	test("nor taken off", ShopRules.takeOff(kept, "GoldGun"), false)
	test("other things can be bought", ShopRules.buy(kept, "Fedora"), true)
	test("a saved skin stays owned", kept.Owned.GoldGun, true)
	test("and stays chosen", kept.Worn.GunSkin, "GoldGun")
end

return `{passed} passed, {#failures} failed\n` .. table.concat(failures, "\n")
