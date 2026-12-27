--!strict
-- Customers in the lobby. The creator decided that at 1 star they run to the side of the lobby and
-- crouch, scared. Starting numbers, to tune by playing.
return table.freeze({
	WalkSpeed = 6, -- players walk at 16
	PauseSeconds = 4, -- wait at each point of their route
	ArriveDistance = 1.5, -- studs
	LegTimeoutSeconds = 15, -- give up on a blocked point and try the next one

	RunSpeed = 14,
	ReactSeconds = 0.6, -- each starts running up to this long after the first star
	RunTimeoutSeconds = 15, -- crouches where it is if it cannot get there
})
