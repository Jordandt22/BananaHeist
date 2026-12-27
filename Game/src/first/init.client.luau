--!strict
-- Covers the screen from the first moment until the game is ready. Every step of the bar is something
-- that really happened. It always goes away, ready or not.
local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedFirst = game:GetService("ReplicatedFirst")
local TeleportService = game:GetService("TeleportService")
local Workspace = game:GetService("Workspace")

local LoadingScreen = require(script:WaitForChild("LoadingScreen"))
local LoadingText = require(script:WaitForChild("LoadingText"))

local LONGEST_SECONDS = 20 -- after the place itself has arrived
local CHECK_SECONDS = 0.1

-- Shares of the bar after each step; the pictures fill the rest.
local ARRIVED, STARTED, IN_WORLD = 0.5, 0.65, 0.8

local player = Players.LocalPlayer
local arrivedWith: any = TeleportService:GetLocalPlayerTeleportData()
local isTravelling = type(arrivedWith) == "table"
local isGoingToRoom = isTravelling and type(arrivedWith.RoomId) == "string"

local screen = LoadingScreen.create(
	if isGoingToRoom then LoadingText.Travelling else LoadingText.Joining,
	if isTravelling then LoadingText.TravelledShare else 0
)
screen.show()
ReplicatedFirst:RemoveDefaultLoadingScreen()
task.spawn(function()
	ContentProvider:PreloadAsync({ screen.picture })
end)

if not game:IsLoaded() then
	game.Loaded:Wait()
end
screen.setProgress(ARRIVED)

local giveUpAt = os.clock() + LONGEST_SECONDS
local function waitFor(what: string, isDone: () -> boolean)
	while not isDone() do
		if os.clock() > giveUpAt then
			warn(`The loading screen stopped waiting for {what}`)
			return
		end
		task.wait(CHECK_SECONDS)
	end
end

waitFor("the client", function()
	return player:GetAttribute("ClientReady") == true
end)
screen.setProgress(STARTED)

-- The menu has no monkeys.
waitFor("the monkey", function()
	local character = player.Character
	return Workspace:GetAttribute("HeistState") == "Menu"
		or (character ~= nil and character:FindFirstChild("HumanoidRootPart") ~= nil)
end)
screen.setProgress(IN_WORLD)

local areLoaded = false
task.spawn(function()
	ContentProvider:PreloadAsync(player:WaitForChild("PlayerGui"):GetChildren())
	areLoaded = true
end)
waitFor("the pictures", function()
	return areLoaded
end)

screen.setProgress(1)
task.wait(LoadingScreen.FillSeconds)
screen.close()
