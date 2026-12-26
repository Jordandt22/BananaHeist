--!strict
-- How the bank manager wanders his office. Starting numbers, to tune by playing.
return table.freeze({
	WalkSpeed = 6, -- players walk at 16
	PauseSeconds = 4, -- wait at each point of his route
	ArriveDistance = 1.5, -- studs
	LegTimeoutSeconds = 15, -- give up on a blocked point and try the next one
})
