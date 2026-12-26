--!strict
-- How guards (later civilians too) see and get suspicious. Starting numbers, to tune by playing.
return table.freeze({
	SightRange = 45, -- studs
	SightHalfAngleDegrees = 35, -- 70 degree cone in front of the head
	NearFillSeconds = 0.8, -- time to be spotted right in front of a guard
	FarFillSeconds = 2.5, -- time to be spotted at the end of the range
	CrouchRangeFactor = 0.6, -- a crouching player is only noticed this much of the range away
	CrouchFillFactor = 1.5, -- and takes this much longer to spot
	DrainSeconds = 3, -- a full meter back to empty
	ThinksPerSecond = 10,
})
