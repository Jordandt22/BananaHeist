--!strict
-- Health of players, guards and customers. Starting numbers, to tune by playing.
return table.freeze({
	PlayerHealth = 100,
	GuardHealth = 100,
	CivilianHealth = 100,
	ReviveShare = 0.5, -- health after being helped up (creator: half)
})
