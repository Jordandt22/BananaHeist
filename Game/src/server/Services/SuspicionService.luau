--!strict
-- Decides whether a player is doing something suspicious.
-- Zones: parts tagged "SuspiciousZone" (their "ZoneName" attribute is the reason shown).
-- Weapons, bags and the drill: the server sets the player attributes "HoldingWeapon", "CarryingBag" and
-- "Drilling".
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Detection = require(ReplicatedStorage.Shared.Detection)

local SuspicionService = {}

SuspicionService.ZONE_TAG = "SuspiciousZone"

function SuspicionService.getReason(player: Player, position: Vector3): string?
	if player:GetAttribute("CarryingBag") == true then
		return "Carrying a bag"
	end
	if player:GetAttribute("Drilling") == true then
		return "Drilling"
	end
	if player:GetAttribute("HoldingWeapon") == true then
		return "Holding a weapon"
	end
	for _, zone in CollectionService:GetTagged(SuspicionService.ZONE_TAG) do
		if zone:IsA("BasePart") and Detection.isInBox(zone.CFrame, zone.Size, position) then
			local name = zone:GetAttribute("ZoneName")
			return if type(name) == "string" then name else "Restricted area"
		end
	end
	return nil
end

return SuspicionService
