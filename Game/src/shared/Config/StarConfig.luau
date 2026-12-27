--!strict
-- What raises the star level. Stars never go down during a heist. The creator decided what raises them
-- (being seen or loud, hurting people, time) and what each level does; the numbers are starting values.
return table.freeze({
	MaxStars = 3, -- version 2 stops at 3
	SpottedStars = 1,
	ShotStars = 1, -- firing the banana gun
	BazookaStars = 3, -- firing the bazooka
	ScreamStars = 1, -- a customer who sees a gun
	DrillStars = 1, -- starting the drill
	RiseSeconds = 60, -- after the first star, one more each time this long passes (approved by the creator)

	-- Knocking a guard or customer out adds a star. At 1 star customers hide, from
	-- GuardWeaponConfig.GunStars guards draw their guns, and at this level more guards arrive.
	BackupStars = 3,
	BackupGapSeconds = 1.5, -- between one arriving guard and the next
})
