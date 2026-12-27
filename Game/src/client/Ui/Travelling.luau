--!strict
-- The loading screen while you go to another server. Reads the player attribute "Travelling": "Room" or
-- "Menu" from the moment the server sends you until you are gone, empty again when that failed.
-- While "EnteringRoom" is still true the server tries another room, so the screen stays.
local Players = game:GetService("Players")
local ReplicatedFirst = game:GetService("ReplicatedFirst")
local TeleportService = game:GetService("TeleportService")

local LoadingScreen = require(ReplicatedFirst.Loading.LoadingScreen)
local LoadingText = require(ReplicatedFirst.Loading.LoadingText)

local Travelling = {}

function Travelling.mount()
	local player = Players.LocalPlayer
	local screen: LoadingScreen.Screen

	-- Ready before it is needed: Roblox only takes it along when it was set before the trip began.
	local function prepare()
		screen = LoadingScreen.create(LoadingText.Travelling, 0)
		TeleportService:SetTeleportGui(screen.gui)
	end
	local function onChange()
		local goal = player:GetAttribute("Travelling")
		if goal then
			screen.setWords(if goal == "Menu" then LoadingText.Joining else LoadingText.Travelling)
			screen.show()
			screen.setProgress(LoadingText.TravelledShare)
		elseif screen.gui.Parent and player:GetAttribute("EnteringRoom") ~= true then
			local old = screen
			prepare()
			old.close()
		end
	end
	prepare()
	player:GetAttributeChangedSignal("Travelling"):Connect(onChange)
	player:GetAttributeChangedSignal("EnteringRoom"):Connect(onChange)
	onChange()
end

return Travelling
