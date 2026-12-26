--!strict
local RunService = game:GetService("RunService")

local NavigationZone = require(script.NavigationZone)
local BagService = require(script.Services.BagService)
local BandanaService = require(script.Services.BandanaService)
local GuardService = require(script.Services.GuardService)
local GunService = require(script.Services.GunService)
local HeistService = require(script.Services.HeistService)
local InjuryService = require(script.Services.InjuryService)
local KeycardService = require(script.Services.KeycardService)
local MovementService = require(script.Services.MovementService)
local PlayerModelService = require(script.Services.PlayerModelService)

NavigationZone.init()
BandanaService.init()
PlayerModelService.init()
InjuryService.init()
MovementService.init()
BagService.init()
KeycardService.init()
HeistService.init()
GuardService.init()
GunService.init()

if RunService:IsStudio() then
	require(script.Dev.DevCommands).init()
end

print("BananaHeist server started")
