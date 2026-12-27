--!strict
-- The banana bazooka. The creator decided Rockets, that a blast knocks out every guard and customer near
-- it, and that firing goes straight to 3 stars (StarConfig.BazookaStars). The rest are starting numbers,
-- to tune by playing. Its price is in ShopConfig. Aiming works as with the banana gun (GunConfig).
return table.freeze({
	Rockets = 2, -- per heist
	Damage = 1000, -- more health than anyone has
	BlastRadius = 9, -- studs; breaks and knocks out everything it touches, also behind walls

	Range = 120, -- studs; it blows up there at the latest
	RocketSpeed = 90, -- studs per second
	ShotSeconds = 2, -- before the next one can be fired
	NoiseRange = 150, -- studs; guards this near come and look, also through walls
})
