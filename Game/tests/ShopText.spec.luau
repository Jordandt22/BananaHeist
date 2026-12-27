--!strict
-- Spec for client/Ui/ShopText. Run the whole file through execute_luau (Edit).
local StarterPlayer = game:GetService("StarterPlayer")
local ShopText =
	require((StarterPlayer.StarterPlayerScripts :: any).Client.Ui.ShopText:Clone()) :: any

local passed, failures = 0, {}
local function test(name: string, actual: any, expected: any)
	if actual == expected then
		passed += 1
	else
		table.insert(failures, `{name}: expected "{expected}", got "{actual}"`)
	end
end

local function facts(state: string?, money: number?, worn: boolean?, off: boolean?)
	return { state = state, price = 300, money = money, worn = worn ~= false, off = off == true }
end
local function card(...)
	return table.concat({ ShopText.getCard(facts(...)) }, "/")
end
local function button(...)
	local found = ShopText.getButton(facts(...))
	return if found then `{found.text}/{found.look}/{found.action}` else "none"
end

test("card for sale", card(nil, 1350), "$300/Plain")
test("card just enough", card(nil, 300), "$300/Plain")
test("card too dear", card(nil, 299), "$300/Dim")
test("card while loading", card(nil, nil), "$300/Dim")
test("card owned", card("Owned", 0), "Owned/Dim")
test("card worn", card("Worn", 0), "Wearing/Worn")

test("buy", button(nil, 1350), "Buy  $300/Yellow/Buy")
test("buy with the last money", button(nil, 300), "Buy  $300/Yellow/Buy")
test("too little", button(nil, 150), "Need $150 more/Grey/nil")
test("loading", button(nil, nil), "Loading/Grey/nil")
test("not saved", button(nil, nil, true, true), "Can't buy now/Grey/nil")
test("wear", button("Owned", 0), "Wear/Yellow/Wear")
test("take off", button("Worn", 0), "Take off/Dark/TakeOff")
test("gear you own", button("Owned", 0, false), "none")
test("gear for sale", button(nil, 300, false), "Buy  $300/Yellow/Buy")

test("money left", ShopText.getLine(facts(nil, 1350)), "You will have $1,050 left")
test("nothing left", ShopText.getLine(facts(nil, 300)), "You will have $0 left")
test("no line when too little", ShopText.getLine(facts(nil, 10)), "")
test("no line when owned", ShopText.getLine(facts("Owned", 10)), "")
local bazooka = facts("Owned", 10, false)
bazooka.shots = 2
test("shots of gear you own", ShopText.getLine(bazooka), "2 shots each heist")
bazooka.state = nil
test("shots only when owned", ShopText.getLine(bazooka), "")
test(
	"line when not saved",
	ShopText.getLine(facts(nil, nil, true, true)),
	"Your progress isn't saved on this visit"
)
test("slot line", ShopText.getSlotLine(true), "You wear one at a time. For looks only.")
test(
	"slot line with its name",
	ShopText.getSlotLine(true, "Hat"),
	"Hat: you wear one at a time. For looks only."
)
test("gear line", ShopText.getSlotLine(false, "Gear"), "Gear: bought once and kept.")

return `{passed} passed, {#failures} failed\n` .. table.concat(failures, "\n")
