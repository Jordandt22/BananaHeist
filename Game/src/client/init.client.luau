--!strict
local RunService = game:GetService("RunService")

local GunController = require(script.Controllers.GunController)
local JumpController = require(script.Controllers.JumpController)
local MovementController = require(script.Controllers.MovementController)

require(script.Controllers.ShiftLockController).init()
require(script.Controllers.CivilianPoseController).init()
require(script.Controllers.CrouchPoseController).init()
require(script.Controllers.DrillController).init()
require(script.Controllers.GuardAttackController).init()
require(script.Controllers.GuardFeetController).init()
require(script.Controllers.GuardIndicatorController).init()
require(script.Controllers.HandsUpController).init()
require(script.Controllers.KeycardPromptController).init()
require(script.Controllers.VanController).init()
require(script.Controllers.VisionConeController).init()

local peel = require(script.Controllers.PeelController).init()
local ready = require(script.Controllers.ReadyController).init()
local movement, gun = MovementController.init(), GunController.init()
require(script.Ui).init({
	sprint = movement.sprint,
	crouch = movement.crouch,
	jump = JumpController.init(),
	aim = gun.aim,
	shoot = gun.shoot,
	peel = peel,
	ready = ready,
})

if RunService:IsStudio() then
	require(script.Controllers.DevHudController).init()
end

print("BananaHeist client started")
