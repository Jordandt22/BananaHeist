--!strict
-- What the banana gun and the bazooka share: giving them to players, where shots start and how often
-- someone may shoot. Each is a Tool with its own tag.
-- Clients read the player attribute "HoldingWeapon": true while any of them is in the hand.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local GunConfig = require(ReplicatedStorage.Shared.Config.GunConfig)
local Characters = require(script.Parent.Characters)
local InjuryService = require(script.Parent.Services.InjuryService)

local Weapons = {}

-- A weapon never blocks anyone or stops a shot.
function Weapons.prepare(tool: Tool, name: string, tag: string)
	for _, part in tool:GetDescendants() do
		if part:IsA("BasePart") then
			part.CanCollide = false
			part.CanQuery = false
			part.CanTouch = false
			part.Massless = true
		end
	end
	tool.Name = name
	tool.CanBeDropped = false
	tool:AddTag(tag)
end

-- Puts the weapon in the player's backpack. It cannot be taken out while they are down.
function Weapons.give(player: Player, character: Model, tool: Tool)
	local isOut = false
	tool.Equipped:Connect(function()
		if InjuryService.isDown(player) then
			local humanoid = Characters.getParts(character)
			if humanoid then
				task.defer(humanoid.UnequipTools, humanoid)
			end
			return
		end
		isOut = true
		player:SetAttribute("HoldingWeapon", true)
	end)
	local function onGone()
		isOut = false
		local inHand = character:FindFirstChildOfClass("Tool")
		if not inHand or inHand == tool then -- otherwise it was swapped for the other weapon
			player:SetAttribute("HoldingWeapon", nil)
		end
	end
	tool.Unequipped:Connect(onGone)
	tool.Destroying:Connect(function()
		if isOut then
			onGone()
		end
	end)
	tool.Parent = player:WaitForChild("Backpack")
end

function Weapons.find(player: Player, tag: string): Tool?
	for _, place in { player:FindFirstChildOfClass("Backpack") :: Instance?, player.Character } do
		for _, tool in place:GetChildren() do
			if tool:IsA("Tool") and tool:HasTag(tag) then
				return tool
			end
		end
	end
	return nil
end

-- Where the player's shots start, or nil when they cannot use a weapon now. With a tag, only that weapon.
function Weapons.getMuzzle(player: Player, tag: string?): Vector3?
	local character = player.Character
	local humanoid, root = Characters.getParts(character)
	local tool = character and character:FindFirstChildOfClass("Tool")
	if
		humanoid
		and root
		and tool
		and (not tag or tool:HasTag(tag))
		and humanoid.Health > 0
		and player:GetAttribute("HoldingWeapon") == true
		and not InjuryService.isDown(player)
		and Workspace:GetAttribute("HeistState") == "Playing"
	then
		return root.Position + Vector3.yAxis * GunConfig.MuzzleHeight
	end
	return nil
end

-- False when this message comes too early. A message may be early by the leeway, but the next one then
-- has to wait longer, so nobody gets more than one per `seconds` for long.
function Weapons.takeTurn(
	turns: { [Player]: number },
	player: Player,
	seconds: number,
	leeway: number
): boolean
	local now = os.clock()
	local due = turns[player] or now
	if now < due - leeway then
		return false
	end
	turns[player] = math.max(now, due) + seconds
	return true
end

return Weapons
