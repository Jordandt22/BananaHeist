--!strict
local RunService = game:GetService("RunService")

local NavigationZone = require(script.NavigationZone)
local MenuService = require(script.Rooms.MenuService)
local RoomService = require(script.Rooms.RoomService)
local ServerKind = require(script.Rooms.ServerKind)
local Travel = require(script.Rooms.Travel)
local SaveService = require(script.Save.SaveService)
local BagService = require(script.Services.BagService)
local BandanaService = require(script.Services.BandanaService)
local BazookaService = require(script.Services.BazookaService)
local BreakService = require(script.Services.BreakService)
local CivilianService = require(script.Services.CivilianService)
local DrillService = require(script.Services.DrillService)
local GuardService = require(script.Services.GuardService)
local GunService = require(script.Services.GunService)
local HeistService = require(script.Services.HeistService)
local InjuryService = require(script.Services.InjuryService)
local KeycardService = require(script.Services.KeycardService)
local MoneyService = require(script.Services.MoneyService)
local MovementService = require(script.Services.MovementService)
local PeelService = require(script.Services.PeelService)
local PlayerModelService = require(script.Services.PlayerModelService)
local ShopService = require(script.Services.ShopService)
local StarService = require(script.Services.StarService)

local isMenu = ServerKind.find() == "Menu"
Travel.init()
if isMenu then
	MenuService.init()
else
	RoomService.init()
end
SaveService.init()
MoneyService.init()
NavigationZone.init()
BandanaService.init()
PlayerModelService.init()
InjuryService.init()
MovementService.init()
BreakService.init()
BagService.init()
KeycardService.init()
DrillService.init()
PeelService.init()
StarService.init()
HeistService.init(isMenu)
GuardService.init()
CivilianService.init()
GunService.init()
BazookaService.init()
ShopService.init()

if RunService:IsStudio() then
	require(script.Dev.DevCommands).init()
end

print("BananaHeist server started")
