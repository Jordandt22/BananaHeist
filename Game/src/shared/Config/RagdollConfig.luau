--!strict
-- How a character falls over when knocked down or slipping. Starting numbers, to tune by playing.
return table.freeze({
	ToppleSpeed = 4, -- radians per second, away from the hit
	SlipSpeed = 7, -- the same, with the feet shooting out from under the body
	SlipLift = 14, -- studs per second upwards on a slip
	MostCarriedSpeed = 20, -- of the speed they had, studs per second
	LeastSeconds = 0.8, -- how long a body stays loose
	MostSeconds = 3,
	RestSpeed = 0.7, -- slower than this it lies still
	MostSlide = 25, -- studs; further from where it fell, something went wrong
})
