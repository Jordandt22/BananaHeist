--!strict
-- How players walk, sprint and crouch. Starting numbers, to tune by playing.
return table.freeze({
	WalkSpeed = 16,
	SprintSpeed = 22,
	CrouchSpeed = 8,

	SprintSeconds = 4, -- a full stamina bar to empty
	RefillSeconds = 6, -- an empty bar to full
	RecoverShare = 0.25, -- after running empty, no sprinting below this share of the bar

	CrouchDrop = 0.6, -- studs the head sinks, for the pose and for what guards can see
})
