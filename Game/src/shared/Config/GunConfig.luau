--!strict
-- The banana gun. The creator decided HandsUpSeconds, the magazines and ReloadSeconds; the rest are
-- starting numbers, to tune by playing.
return table.freeze({
	Damage = 34, -- three hits knock a guard out (HealthConfig.GuardHealth)
	MagazineSize = 6, -- shots
	Magazines = 2, -- per player for the whole heist, one of them in the gun
	ReloadSeconds = 2, -- no shooting meanwhile
	HandsUpSeconds = 5, -- the manager stays frozen this long after the aim leaves him

	Range = 100, -- studs
	ShotSeconds = 1, -- between shots
	BallSpeed = 160, -- studs per second, only for show: people are hit at once, glass when it gets there
	AssistRadius = 2, -- studs a shot may pass from the middle of a guard and still hit
	AssistSeconds = 0.4, -- it also counts where the guard was up to this long ago (see GunService)
	NoiseRange = 60, -- studs; guards this near come and look, also through walls
	HandsUpRange = 40, -- studs

	MuzzleHeight = 0.6, -- studs above the middle of the monkey, where shots start
	CameraOffset = Vector3.new(2.1, 0.6, 0), -- looking over the shoulder while holding it
})
