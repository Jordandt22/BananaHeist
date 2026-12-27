--!strict
-- The banana gun. HandsUpSeconds was approved by the creator; the rest are starting numbers, to
-- tune by playing.
return table.freeze({
	Damage = 34, -- three hits knock a guard out (HealthConfig.GuardHealth)
	Ammo = 5, -- shots per player for the whole heist
	HandsUpSeconds = 5, -- the manager stays frozen this long after the aim leaves him

	Range = 100, -- studs
	ReloadSeconds = 1,
	AssistRadius = 2, -- studs a shot may pass from the middle of a guard and still hit
	AssistSeconds = 0.4, -- it also counts where the guard was up to this long ago (see GunService)
	NoiseRange = 60, -- studs; guards this near come and look, also through walls
	HandsUpRange = 40, -- studs

	MuzzleHeight = 0.5, -- studs above the middle of the monkey, where shots start
	CameraOffset = Vector3.new(1.75, 0.5, 0), -- looking over the shoulder while holding it
})
