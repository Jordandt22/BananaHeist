--!strict
-- How the getaway van drives off once everyone is in.
return table.freeze({
	DoorSeconds = 0.6, -- the rear doors swing shut, then it drives
	DriveSeconds = 3, -- how long the drive is shown before the heist counts as won
	Acceleration = 14, -- studs per second squared
	MaxDistance = 80, -- studs; it stops here, behind the win screen, still on the road
	WheelRadius = 1.58, -- studs, as in the model
	CameraOffset = Vector3.new(10, 7, 21), -- from the van: to its right, up, behind it
	CameraHeight = 4, -- studs above the van's floor that the camera looks at
})
