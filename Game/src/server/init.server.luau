--!strict
local RunService = game:GetService("RunService")

local NavigationZone = require(script.NavigationZone)
local BagService = require(script.Services.BagService)
local BandanaService = require(script.Services.BandanaService)
local CivilianService = require(script.Services.CivilianService)
local DrillService = require(script.Services.DrillService)
local GuardService = require(script.Services.GuardService)
local GunService = require(script.Services.GunService)
local HeistService = require(script.Services.HeistService)
local InjuryService = require(script.Services.InjuryService)
local KeycardService = require(script.Services.KeycardService)
local MovementService = require(script.Services.MovementService)
local PeelService = require(script.Services.PeelService)
local PlayerModelService = require(script.Services.PlayerModelService)
local StarService = require(script.Services.StarService)

NavigationZone.init()
BandanaService.init()
PlayerModelService.init()
InjuryService.init()
MovementService.init()
BagService.init()
KeycardService.init()
DrillService.init()
PeelService.init()
StarService.init()
HeistService.init()
GuardService.init()
CivilianService.init()
GunService.init()

if RunService:IsStudio() then
	require(script.Dev.DevCommands).init()
end

print("BananaHeist server started")
