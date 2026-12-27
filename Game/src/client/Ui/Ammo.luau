--!strict
-- How many banana shots you have left, for every piece of the UI that shows it.
local Players = game:GetService("Players")

local LOW = 2 -- from here the number is red

local Ammo = {}

-- Calls back now and whenever the number changes.
function Ammo.watch(render: (left: number, low: boolean) -> ())
	local player = Players.LocalPlayer
	local function update()
		local left = player:GetAttribute("Ammo")
		if type(left) == "number" then
			render(left, left <= LOW)
		end
	end
	player:GetAttributeChangedSignal("Ammo"):Connect(update)
	update()
end

return Ammo
