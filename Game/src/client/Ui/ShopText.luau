--!strict
-- The shop's words, and what its button does, from what you own and how much you have. No engine calls
-- (spec: Game/tests/ShopText.spec.luau).
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Money = require(ReplicatedStorage.Shared.Money)

-- `state` is the player attribute of the item: "Owned", "Worn", or nil when it is for sale. `money` is
-- nil while loading and when nothing is saved for you. `worn`: it is something to wear. `shots`: what a
-- weapon starts each heist with.
export type Facts = {
	state: string?,
	price: number,
	money: number?,
	worn: boolean,
	off: boolean,
	shots: number?,
}
export type Button = { text: string, look: string, action: string? }

local ShopText = {
	title = "Shop",
}

-- Under the name on a card, and how it looks: "Plain", "Dim" or "Worn" (with a tick).
function ShopText.getCard(facts: Facts): (string, string)
	if facts.state == "Worn" then
		return "Wearing", "Worn"
	elseif facts.state then
		return "Owned", "Dim"
	end
	local canPay = facts.money ~= nil and facts.money >= facts.price
	return Money.format(facts.price), if canPay then "Plain" else "Dim"
end

-- Looks: "Yellow", "Grey" (cannot be pressed) or "Dark". Nil when there is nothing to do.
function ShopText.getButton(facts: Facts): Button?
	if facts.state == "Worn" then
		return { text = "Take off", look = "Dark", action = "TakeOff" }
	elseif facts.state then
		return if facts.worn then { text = "Wear", look = "Yellow", action = "Wear" } else nil
	elseif not facts.money then
		return { text = if facts.off then "Can't buy now" else "Loading", look = "Grey" }
	elseif facts.money < facts.price then
		return { text = `Need {Money.format(facts.price - facts.money)} more`, look = "Grey" }
	end
	return { text = `Buy  {Money.format(facts.price)}`, look = "Yellow", action = "Buy" }
end

-- Above the button.
function ShopText.getLine(facts: Facts): string
	if facts.state then
		return if facts.shots then `{facts.shots} shots each heist` else ""
	elseif not facts.money then
		return if facts.off then "Your progress isn't saved on this visit" else ""
	elseif facts.money < facts.price then
		return ""
	end
	return `You will have {Money.format(facts.money - facts.price)} left`
end

-- Above the cards. `name` is the slot's, where its tab does not say it.
function ShopText.getSlotLine(worn: boolean, name: string?): string
	local words = if worn
		then "You wear one at a time. For looks only."
		else "Bought once and kept."
	return if name
		then `{name}: {string.lower(string.sub(words, 1, 1))}{string.sub(words, 2)}`
		else words
end

return ShopText
