--!strict
-- How an amount of money is written, everywhere in the game: $1,500. Spec: tests/Money.spec.luau.
local MoneyConfig = require(script.Parent.Config.MoneyConfig)

local Money = {}

function Money.format(amount: number): string
	local digits = string.format("%.0f", math.abs(amount))
	local grouped = digits:reverse():gsub("(%d%d%d)", "%1,"):reverse():gsub("^,", "")
	return `{if amount < 0 then "-" else ""}{MoneyConfig.Symbol}{grouped}`
end

return Money
