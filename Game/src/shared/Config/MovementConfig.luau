--!strict
-- How players walk, sprint and crouch. Starting numbers, to tune by playing.
return table.freeze({
	WalkSpeed = 16,
	SprintSpeed = 22,
	CrouchSpeed = 8,

	SprintSeconds = 4, -- a full stamina bar to empty
	RefillSeconds = 6, -- an empty bar to full
	RecoverShare = 0.25, -- after running empty, no sprinting below this share of the bar

	-- Sprint and press crouch to roll. The creator decided that it dodges batons and bullets for a moment
	-- and costs stamina.
	RollSpeed = 30, -- studs per second
	RollSeconds = 0.5, -- nothing hits you meanwhile
	RollGapSeconds = 0.5, -- after a roll, until the next one
	RollStaminaShare = 0.25, -- of a full bar

	CrouchDrop = 1.14, -- studs the head sinks, for the pose and for what guards can see
})
