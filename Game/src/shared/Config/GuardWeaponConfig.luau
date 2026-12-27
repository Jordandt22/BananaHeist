--!strict
-- The guards' baton and pistol. Starting numbers, to tune by playing. The creator decided that the
-- baton knocks down at once after a wind-up you can dodge, and that guns come out at 2 stars.
return table.freeze({
	SwingDistance = 5, -- studs across the floor at which a swing starts; above GuardConfig.ChaseStopDistance
	SwingReach = 6, -- studs; still this near when it lands and you are hit
	SwingHeight = 6, -- studs up or down, enough for someone on the teller counter
	SwingHalfAngleDegrees = 70, -- in front of the guard
	WindUpSeconds = 0.8, -- the time you have to get away
	WindUpSpeed = 4, -- studs per second while winding up
	RecoverSeconds = 0.9, -- stands still after a swing

	GunStars = 2, -- star level from which guards draw their guns
	GunBeyond = 14, -- studs; takes the gun out when you are farther than this
	BatonWithin = 9, -- studs; swaps back to the baton when you are this near
	GunRange = 45, -- studs
	AimSeconds = 0.8, -- from drawing the gun to the first shot
	ShotSeconds = 1.6, -- between shots
	BulletDamage = 20,
	BulletSpeed = 90, -- studs per second; from far away you can still sidestep
	BulletRadius = 1.8, -- studs a bullet may pass from your middle and still hit
	BulletLead = 1, -- 0 to 1: how well a guard can guess where you are running; random up to this
})
