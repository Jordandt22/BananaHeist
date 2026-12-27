--!strict
-- The shots of your weapons and whether the gun is being reloaded, for every piece of the UI that shows
-- it. Reads the player attributes "Ammo", "SpareAmmo", "ReloadedAt" (server time a reload is done),
-- "Rockets" (the bazooka's shots, empty when you do not own one) and "InHand" ("Gun" or "Bazooka").
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local GunConfig = require(ReplicatedStorage.Shared.Config.GunConfig)

local LOW = 2 -- from here down the number is red

export type Shots = {
	loaded: number,
	spare: number,
	low: boolean,
	reloading: boolean,
	rockets: number?,
	bazooka: boolean, -- it is what you hold
}

local Ammo = {}

function Ammo.isBazooka(): boolean
	return Players.LocalPlayer:GetAttribute("InHand") == "Bazooka"
end

-- Calls back now and whenever something changes.
function Ammo.watch(render: (shots: Shots) -> ())
	local player = Players.LocalPlayer
	local function update()
		local loaded, spare = player:GetAttribute("Ammo"), player:GetAttribute("SpareAmmo")
		if type(loaded) == "number" and type(spare) == "number" then
			local reloading = player:GetAttribute("ReloadedAt") ~= nil
			local rockets = player:GetAttribute("Rockets")
			render({
				loaded = loaded,
				spare = spare,
				low = loaded <= LOW,
				reloading = reloading,
				rockets = if type(rockets) == "number" then rockets else nil,
				bazooka = Ammo.isBazooka(),
			})
		end
	end
	for _, name in { "Ammo", "SpareAmmo", "ReloadedAt", "Rockets", "InHand" } do
		player:GetAttributeChangedSignal(name):Connect(update)
	end
	update()
end

-- How far the reload is, 0 to 1, or nil when there is none. The gun goes on reloading while you hold the
-- bazooka, but then it is not shown.
function Ammo.getReload(): number?
	local doneAt = Players.LocalPlayer:GetAttribute("ReloadedAt")
	if type(doneAt) ~= "number" or Ammo.isBazooka() then
		return nil
	end
	local left = doneAt - Workspace:GetServerTimeNow()
	return math.clamp(1 - left / GunConfig.ReloadSeconds, 0, 1)
end

return Ammo
