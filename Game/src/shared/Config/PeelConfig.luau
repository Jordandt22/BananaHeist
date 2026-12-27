--!strict
-- Banana peels. How many, and how long a guard stays down, are the creator's rules; the rest are starting
-- values, to tune by playing.
return table.freeze({
	PeelsPerHeist = 2, -- each player
	SlipSeconds = 5,

	DropBack = 3, -- studs behind the player
	WallGap = 1, -- studs it stays away from a wall behind the player
	DropGapSeconds = 0.5, -- between two peels, so one press never drops both
	StepRadius = 1.5, -- studs from the middle of the peel to the middle of the guard
	StepHeight = 5, -- studs the middle of the guard may be above the peel
})
