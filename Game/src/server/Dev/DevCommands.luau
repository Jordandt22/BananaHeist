--!strict
-- Chat commands for testing. They only exist in Studio (see init.server.luau).
local Players = game:GetService("Players")
local TextChatService = game:GetService("TextChatService")

local Characters = require(script.Parent.Parent.Characters)
local MenuService = require(script.Parent.Parent.Rooms.MenuService)
local RoomService = require(script.Parent.Parent.Rooms.RoomService)
local BagService = require(script.Parent.Parent.Services.BagService)
local BazookaService = require(script.Parent.Parent.Services.BazookaService)
local BreakService = require(script.Parent.Parent.Services.BreakService)
local Bullets = require(script.Parent.Parent.Services.Bullets)
local CivilianService = require(script.Parent.Parent.Services.CivilianService)
local DrillService = require(script.Parent.Parent.Services.DrillService)
local GuardService = require(script.Parent.Parent.Services.GuardService)
local GunService = require(script.Parent.Parent.Services.GunService)
local HeistService = require(script.Parent.Parent.Services.HeistService)
local InjuryService = require(script.Parent.Parent.Services.InjuryService)
local KeycardService = require(script.Parent.Parent.Services.KeycardService)
local MoneyService = require(script.Parent.Parent.Services.MoneyService)
local PeelService = require(script.Parent.Parent.Services.PeelService)
local ShopService = require(script.Parent.Parent.Services.ShopService)
local StarService = require(script.Parent.Parent.Services.StarService)
local TestArena = require(script.Parent.TestArena)

local BLAST_RADIUS = 8 -- studs

local COMMANDS: { [string]: (player: Player, text: string) -> () } = {
	["/go"] = HeistService.begin,
	["/arena"] = TestArena.send,
	["/weapon"] = GunService.toggle,
	["/bag"] = BagService.toggle,
	["/card"] = KeycardService.toggle,
	["/down"] = function(player)
		InjuryService.knockDown(player)
	end,
	["/up"] = InjuryService.helpUp,
	["/hurt"] = function(player)
		Bullets.strike(player)
	end,
	["/blast"] = function(player)
		local _, root = Characters.getParts(player.Character)
		if root then
			BreakService.blast(root.Position, BLAST_RADIUS)
		end
	end,
	["/whole"] = BreakService.reset,
	["/ammo"] = GunService.refill,
	["/rocket"] = BazookaService.refill,
	["/peel"] = PeelService.refill,
	["/money"] = function(player)
		MoneyService.add(player, 500)
	end,
	["/newsave"] = ShopService.startOver,
	["/play"] = function(player)
		MenuService.enter(player, "Play")
	end,
	["/private"] = function(player)
		MenuService.enter(player, "Private")
	end,
	["/join"] = function(player, text)
		MenuService.enter(player, "Code", text:sub(#"/join " + 1))
	end,
	["/leave"] = RoomService.leave,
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
		command.Triggered:Connect(function(source, text)
			local player = Players:GetPlayerByUserId(source.UserId)
			if player then
				run(player, text)
			end
		end)
		command.Parent = TextChatService
	end
end

return DevCommands
