--!strict
-- Chat commands for testing. They only exist in Studio (see init.server.luau).
local Players = game:GetService("Players")
local TextChatService = game:GetService("TextChatService")

local GuardWeaponConfig =
	require(game:GetService("ReplicatedStorage").Shared.Config.GuardWeaponConfig)
local BagService = require(script.Parent.Parent.Services.BagService)
local CivilianService = require(script.Parent.Parent.Services.CivilianService)
local DrillService = require(script.Parent.Parent.Services.DrillService)
local GuardService = require(script.Parent.Parent.Services.GuardService)
local GunService = require(script.Parent.Parent.Services.GunService)
local HeistService = require(script.Parent.Parent.Services.HeistService)
local InjuryService = require(script.Parent.Parent.Services.InjuryService)
local KeycardService = require(script.Parent.Parent.Services.KeycardService)
local PeelService = require(script.Parent.Parent.Services.PeelService)
local StarService = require(script.Parent.Parent.Services.StarService)
local TestArena = require(script.Parent.TestArena)

local COMMANDS: { [string]: (Player) -> () } = {
	["/go"] = HeistService.begin,
	["/arena"] = TestArena.send,
	["/weapon"] = GunService.toggle,
	["/bag"] = BagService.toggle,
	["/card"] = KeycardService.toggle,
	["/down"] = InjuryService.knockDown,
	["/hurt"] = function(player)
		InjuryService.hurt(player, GuardWeaponConfig.BulletDamage)
	end,
	["/ammo"] = GunService.refill,
	["/peel"] = PeelService.refill,
	["/drill"] = DrillService.skip,
	["/star"] = function()
		StarService.add()
	end,
	["/calm"] = function()
		StarService.reset()
		GuardService.reset()
		CivilianService.reset()
	end,
}

local DevCommands = {}

function DevCommands.init()
	for alias, run in COMMANDS do
		local command = Instance.new("TextChatCommand")
		command.Name = "Dev" .. alias:sub(2)
		command.PrimaryAlias = alias
		command.Triggered:Connect(function(source)
			local player = Players:GetPlayerByUserId(source.UserId)
			if player then
				run(player)
			end
		end)
		command.Parent = TextChatService
	end
end

return DevCommands
