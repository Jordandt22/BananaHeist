--!strict
return table.freeze({
	OpenSeconds = 2, -- how long the vault door takes to swing (or slide) open
	WheelSeconds = 0.8, -- a wheel spins this long before the door moves
	WheelDegrees = 360, -- keep it a multiple of 60, so the spokes end as they started
})
