--!strict
-- Drilling the vault door open. The creator decided the 30 seconds, that the noise brings guards, that a
-- player has to stay with the drill, that it stops when it overheats and has to be restarted, and that
-- cooling too early does nothing. The other numbers are starting values, to tune by playing.
return table.freeze({
	DrillSeconds = 30, -- running time for the whole door
	StartSeconds = 1, -- holding the button
	RestartSeconds = 3, -- the same after it overheated
	Reach = 6, -- studs, to start it
	StayDistance = 1.5, -- studs the player may move before the drill stops

	HeatSeconds = 8, -- from cold to the end of the heat bar
	CoolFrom = 0.62, -- share of the heat bar where cooling starts to work
	OverheatAt = 0.86, -- share where the drill stops
	OverheatLeewaySeconds = 0.25, -- a tap at the last moment still has to travel to the server

	NoiseRange = 60, -- studs, like a shot
	NoiseSeconds = 4, -- between one noise and the next

	-- Where the player stands, seen from the spot that is drilled: what fits the monkey's arm and the drill.
	StandBack = 2.68,
	StandLeft = 0.98,
})
