--!strict
-- Bags of bananas. Starting numbers, to tune by playing.
return table.freeze({
	BagsInVault = 20, -- per heist, far more than one load each; a player carries one at a time
	GrabSeconds = 3, -- filling a bag in the vault
	PickUpSeconds = 0.5, -- taking a dropped bag
	Reach = 8, -- studs
})
