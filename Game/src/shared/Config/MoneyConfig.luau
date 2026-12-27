--!strict
-- The money. The creator chose the name, the dollar sign and the pay; the pay is a starting value, to
-- tune by playing. Write amounts with shared/Money.
return table.freeze({
	Name = "Banana Bucks",
	Symbol = "$",
	BagPay = 50, -- for each player, for each bag in the van, once it gets away
	Most = 1_000_000_000, -- nobody can have more
})
