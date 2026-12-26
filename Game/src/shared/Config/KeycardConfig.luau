--!strict
-- The manager's keycard. Starting numbers, to tune by playing.
return table.freeze({
	StealSeconds = 1.5, -- holding the button behind the manager
	StealReach = 6, -- studs
	BehindHalfAngleDegrees = 70, -- how far off straight behind still counts
	PickUpSeconds = 0.5, -- taking a dropped card
	UseSeconds = 1, -- at the reader
	Reach = 8, -- studs, for the reader and a dropped card
})
