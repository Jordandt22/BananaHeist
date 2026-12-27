--!strict
-- Things that break. Starting numbers, to tune by playing.
return table.freeze({
	MostParts = 12, -- of a broken thing; only its biggest parts turn into chunks
	MostChunks = 36, -- for each broken thing
	MostFlying = 120, -- chunks at one time, so a phone keeps up
	ChunkSize = 1.1, -- studs; bigger when there would be too many
	ChunkSpeed = 16, -- studs per second, away from the hit
	ChunkSeconds = 3, -- before a chunk shrinks away
	ShownWithin = 150, -- studs from the camera
	ShotPush = 2, -- studs before the glass from where a shot pushes the pieces away
})
