--!strict
-- How guards patrol, chase and search. Starting numbers, to tune by playing.
return table.freeze({
	WalkSpeed = 8, -- players walk at 16
	PauseSeconds = 1.5, -- wait at each patrol point
	ArriveDistance = 1.5, -- studs
	LegTimeoutSeconds = 20, -- give up on a blocked point and try the next one

	ChaseSpeed = 14, -- a little slower than a player, so running away works
	ChaseStopDistance = 4, -- studs
	CatchDistance = 5, -- studs across the floor; keep it above ChaseStopDistance
	CatchHeight = 6, -- studs up or down, enough for someone on the teller counter
	LoseSightSeconds = 1, -- still knows where you went just after you leave view
	RepathSeconds = 0.5,

	SearchSpeed = 10,
	SearchSeconds = 8, -- looking around, once it reaches the last place it saw you
	SearchRadius = 14, -- studs around the last place it saw you
})
