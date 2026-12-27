--!strict
-- The light on the floor that shows what a guard can see. The creator decided that it shows only for
-- nearby guards; how near is a starting value, to tune by playing. How far guards really see is in
-- DetectionConfig.
return table.freeze({
	ShowRange = 60, -- studs between you and the guard
	FadeRange = 10, -- it fades out over the last studs of that

	-- The creator chose white, yellow and red. How see-through they are is a starting value.
	CalmColor = Color3.fromHex("#FFFFFF"),
	NoticingColor = Color3.fromHex("#FFD23F"),
	NoticingFrom = 0.2, -- fully yellow once the "?" is this full
	ChaseColor = Color3.fromHex("#EF4B4B"),
	CalmTransparency = 0.6, -- at the guard's feet
	NoticingTransparency = 0.65, -- the same, when the "?" is full or in a chase
	CalmBrightness = 2.5, -- else white hardly shows on the pale lobby floor
	NoticingBrightness = 1, -- brighter washes out the yellow and red
	EdgeTransparency = 0.88, -- at the far end
})
