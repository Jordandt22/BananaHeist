--!strict
-- Chat commands for testing. They only exist in Studio (see init.server.luau).
local Players = game:GetService("Players")
local TextChatService = game:GetService("TextChatService")

local BagService = require(script.Parent.Parent.Services.BagService)
local GuardService = require(script.Parent.Parent.Services.GuardService)
local GunService = require(script.Parent.Parent.Services.GunService)
local InjuryService = require(script.Parent.Parent.Services.InjuryService)
local KeycardService = require(script.Parent.Parent.Services.KeycardService)
local StarService = require(script.Parent.Parent.Services.StarService)
local TestArena = require(script.Parent.TestArena)

local COMMANDS: { [string]: (Player) -> () } = {
	["/arena"] = TestArena.send,
	["/weapon"] = GunService.toggle,
	["/bag"] = BagService.toggle,
	["/card"] = KeycardService.toggle,
	["/down"] = InjuryService.knockDown,
	["/calm"] = function()
		StarService.reset()
		GuardService.reset()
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
