--!strict
-- Bullets from the guards' guns. They fly, so you can step aside; walls and furniture stop them. Glass
-- does too, and breaks.
-- Clients draw the flight themselves from the remote "GuardShot": the guard, where it starts, where it
-- would end. The player attribute "BulletHitAt" is the server time a bullet last hit them.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local GuardWeaponConfig = require(ReplicatedStorage.Shared.Config.GuardWeaponConfig)
local Characters = require(script.Parent.Parent.Characters)
local BreakService = require(script.Parent.BreakService)
local CombatRules = require(script.Parent.CombatRules)
local InjuryService = require(script.Parent.InjuryService)

type Bullet = { position: Vector3, ending: Vector3, glass: Model? }

local Bullets = {}

local flying: { Bullet } = {}
local remote = Instance.new("RemoteEvent")
remote.Name = "GuardShot"

-- A bullet from this place hits the player.
function Bullets.strike(player: Player, from: Vector3?)
	if InjuryService.canBeCaught(player) then
		player:SetAttribute("BulletHitAt", Workspace:GetServerTimeNow())
		InjuryService.hurt(player, GuardWeaponConfig.BulletDamage, from)
	end
end

local function findHit(from: Vector3, to: Vector3): Player?
	local nearest: Player?, nearestDistance = nil, math.huge
	for _, player in Players:GetPlayers() do
		local _, root = Characters.getParts(player.Character)
		if
			root
			and (root.Position - to):Dot(to - from) <= 0 -- not beyond the glass or wall it stops at
			and InjuryService.canBeHit(player)
			and CombatRules.distanceToPath(from, to, root.Position)
				<= GuardWeaponConfig.BulletRadius
		then
			local distance = (root.Position - from).Magnitude
			if distance < nearestDistance then
				nearest, nearestDistance = player, distance
			end
		end
	end
	return nearest
end

-- True when the bullet is done.
local function fly(bullet: Bullet, dt: number): boolean
	local left = bullet.ending - bullet.position
	local step = GuardWeaponConfig.BulletSpeed * dt
	local arrives = step >= left.Magnitude
	local place = if arrives then bullet.ending else bullet.position + left.Unit * step
	local player = findHit(bullet.position, place)
	if player then
		Bullets.strike(player, bullet.position)
	elseif arrives and bullet.glass then
		BreakService.shoot(bullet.glass, bullet.position, place)
	end
	bullet.position = place
	return arrives or player ~= nil
end

-- `params` leaves out everyone: only walls and furniture stop the line.
function Bullets.fire(guard: Model, from: Vector3, toward: Vector3, params: RaycastParams)
	local path = toward - from
	if path.Magnitude < 1e-3 then
		return
	end
	local reach = path.Unit * GuardWeaponConfig.GunRange
	local hit = Workspace:Raycast(from, reach, params)
	local ending = if hit then hit.Position else from + reach
	table.insert(flying, {
		position = from,
		ending = ending,
		glass = BreakService.findGlass(if hit then hit.Instance else nil),
	})
	remote:FireAllClients(guard, from, ending)
end

function Bullets.init()
	remote.Parent = ReplicatedStorage
	RunService.Heartbeat:Connect(function(dt)
		if #flying > 0 and Workspace:GetAttribute("HeistState") ~= "Playing" then
			table.clear(flying)
		end
		for index = #flying, 1, -1 do
			if fly(flying[index], dt) then
				table.remove(flying, index)
			end
		end
	end)
end

return Bullets
