--!strict
local RunService = game:GetService("RunService")

local GunController = require(script.Controllers.GunController)
local JumpController = require(script.Controllers.JumpController)
local MovementController = require(script.Controllers.MovementController)

require(script.Controllers.ShiftLockController).init()
require(script.Controllers.CrouchPoseController).init()
require(script.Controllers.GuardFeetController).init()
require(script.Controllers.GuardIndicatorController).init()
require(script.Controllers.HandsUpController).init()
require(script.Controllers.KeycardPromptController).init()
require(script.Controllers.VanController).init()

local movement, gun = MovementController.init(), GunController.init()
require(script.Ui).init({
	sprint = movement.sprint,
	crouch = movement.crouch,
	jump = JumpController.init(),
	aim = gun.aim,
	shoot = gun.shoot,
})

if RunService:IsStudio() then
	require(script.Controllers.DevHudController).init()
end

print("BananaHeist client started")
