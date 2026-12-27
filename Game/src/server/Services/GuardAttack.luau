--!strict
-- How one guard attacks while it chases: a baton with a wind-up you can dodge, and from 2 stars a bullet
-- gun for players farther away.
-- Clients read the attributes "Weapon" ("Baton", "Gun" or empty) and "SwingAt" (server time a swing
-- lands, only during the wind-up) on models tagged "Guard".
-- Models: ServerStorage.Props.GuardBaton and GuardGun, each a Model with a PrimaryPart. They sit in the
-- right hand like a Tool does: the attachment "Grip" in the PrimaryPart goes on the hand's
-- RightGripAttachment. Without them, plain blocks. A guard model with bigger hands can have the number
-- attribute "PropScale": how much larger its weapons are.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local Workspace = game:GetService("Workspace")

local GuardConfig = require(ReplicatedStorage.Shared.Config.GuardConfig)
local GuardWeaponConfig = require(ReplicatedStorage.Shared.Config.GuardWeaponConfig)
local Held = require(script.Parent.Parent.Held)
local CombatRules = require(script.Parent.CombatRules)
local Bullets = require(script.Parent.Bullets)
local InjuryService = require(script.Parent.InjuryService)
local StarService = require(script.Parent.StarService)

type Look = { prop: string, size: Vector3, grip: Vector3, color: Color3 }

local LOOKS: { [CombatRules.Weapon]: Look } = {
	Baton = {
		prop = "GuardBaton",
		size = Vector3.new(0.3, 2.4, 0.3),
		grip = Vector3.new(0, -0.9, 0),
		color = Color3.fromRGB(40, 40, 48),
	},
	Gun = {
		prop = "GuardGun",
		size = Vector3.new(0.4, 0.5, 1.6),
		grip = Vector3.new(0, -0.1, 0.5),
		color = Color3.fromRGB(58, 60, 66),
	},
}
local MUZZLE_HEIGHT = 1 -- studs above the middle of the guard, where bullets start

export type Target = { player: Player, root: BasePart }

local GuardAttack = {}
GuardAttack.__index = GuardAttack

export type GuardAttack = typeof(setmetatable(
	{} :: {
		model: Model,
		root: BasePart,
		head: BasePart,
		sight: RaycastParams,
		weapon: CombatRules.Weapon?,
		prop: Instance?,
		swingAt: number?, -- when the swing lands
		readyAt: number, -- when it can move and swing again
		shootAt: number,
	},
	GuardAttack
))

-- `sight` says what a baton and a bullet pass through.
function GuardAttack.new(
	model: Model,
	root: BasePart,
	head: BasePart,
	sight: RaycastParams
): GuardAttack
	return setmetatable({
		model = model,
		root = root,
		head = head,
		sight = sight,
		weapon = nil,
		prop = nil,
		swingAt = nil,
		readyAt = 0,
		shootAt = 0,
	}, GuardAttack)
end

local function createProp(look: Look): (Model, BasePart)
	local props = ServerStorage:FindFirstChild("Props")
	local template = props and props:FindFirstChild(look.prop)
	if template and template:IsA("Model") and template.PrimaryPart then
		local copy = template:Clone()
		return copy, copy.PrimaryPart :: BasePart
	end
	local model = Instance.new("Model")
	model:SetAttribute("Placeholder", true)
	local part = Instance.new("Part")
	part.Size = look.size
	part.Color = look.color
	part.Material = Enum.Material.SmoothPlastic
	local grip = Instance.new("Attachment")
	grip.Name = "Grip"
	grip.Position = look.grip
	grip.Parent = part
	part.Parent = model
	model.PrimaryPart = part
	return model, part
end

local function hold(self: GuardAttack, weapon: CombatRules.Weapon?)
	if self.weapon == weapon then
		return
	end
	self.weapon = weapon
	self.model:SetAttribute("Weapon", weapon)
	if self.prop then
		self.prop:Destroy()
		self.prop = nil
	end
	if weapon == "Gun" then
		self.shootAt = os.clock() + GuardWeaponConfig.AimSeconds
	end
	if not weapon then
		return
	end
	local prop, primary = createProp(LOOKS[weapon])
	prop.Name = "Weapon"
	local scale = self.model:GetAttribute("PropScale")
	if type(scale) == "number" and scale > 0 then
		prop:ScaleTo(prop:GetScale() * scale) -- the Grip scales along
	end
	local grip = primary:FindFirstChild("Grip")
	local held = Held.attach(
		prop,
		if grip and grip:IsA("Attachment") then grip.CFrame else CFrame.identity,
		self.model
	)
	if not held then
		prop:Destroy()
		return
	end
	self.prop = prop
end

local function setSwingAt(self: GuardAttack, swingAt: number?)
	self.swingAt = swingAt
	self.model:SetAttribute(
		"SwingAt",
		if swingAt then Workspace:GetServerTimeNow() + swingAt - os.clock() else nil
	)
end

local function canReach(self: GuardAttack, target: Target, reach: number): boolean
	local eye, place = self.head.Position, target.root.Position
	return CombatRules.isNear(place - self.root.Position, reach, GuardWeaponConfig.SwingHeight)
		and Workspace:Raycast(eye, place - eye, self.sight) == nil
end

-- Everyone still in front of the guard goes down.
local function land(self: GuardAttack, people: { Target })
	for _, person in people do
		if
			InjuryService.canBeHit(person.player)
			and canReach(self, person, GuardWeaponConfig.SwingReach)
			and CombatRules.isInFront(
				self.root.CFrame.LookVector,
				person.root.Position - self.root.Position,
				GuardWeaponConfig.SwingHalfAngleDegrees
			)
		then
			InjuryService.knockDown(person.player, self.root.Position)
		end
	end
end

local function shoot(self: GuardAttack, target: Target)
	local from = self.root.Position + Vector3.yAxis * MUZZLE_HEIGHT
	local place = target.root.Position
	local seconds = (place - from).Magnitude / GuardWeaponConfig.BulletSpeed
	local running = target.root.AssemblyLinearVelocity * Vector3.new(1, 0, 1)
	local lead = running * seconds * math.random() * GuardWeaponConfig.BulletLead
	Bullets.fire(self.model, from, place + lead, self.sight)
end

-- Call every think of a chase. `target` is who it is after, `inView` whether it sees them now, `people`
-- everyone a swing can hit. Returns how fast the guard may walk.
function GuardAttack.step(
	self: GuardAttack,
	target: Target?,
	inView: boolean,
	people: { Target }
): number
	local now = os.clock()
	local swingAt = self.swingAt
	if swingAt then
		if now < swingAt then
			return GuardWeaponConfig.WindUpSpeed
		end
		land(self, people)
		setSwingAt(self, nil)
		self.readyAt = now + GuardWeaponConfig.RecoverSeconds
	end
	if now < self.readyAt then
		return 0
	end
	if not target then
		hold(self, self.weapon or "Baton")
		return GuardConfig.ChaseSpeed
	end

	if canReach(self, target, GuardWeaponConfig.SwingDistance) then
		hold(self, "Baton")
		setSwingAt(self, now + GuardWeaponConfig.WindUpSeconds)
		return GuardWeaponConfig.WindUpSpeed
	end
	local distance = ((target.root.Position - self.root.Position) * Vector3.new(1, 0, 1)).Magnitude
	hold(self, CombatRules.pickWeapon(self.weapon, StarService.get(), distance, GuardWeaponConfig))
	if
		self.weapon == "Gun"
		and inView
		and distance <= GuardWeaponConfig.GunRange
		and now >= self.shootAt
	then
		self.shootAt = now + GuardWeaponConfig.ShotSeconds
		shoot(self, target)
	end
	return GuardConfig.ChaseSpeed
end

function GuardAttack.isSwinging(self: GuardAttack): boolean
	return self.swingAt ~= nil
end

-- Stops a swing that has not landed yet.
function GuardAttack.cancel(self: GuardAttack)
	if self.swingAt then
		setSwingAt(self, nil)
	end
	self.readyAt = 0
end

function GuardAttack.putAway(self: GuardAttack)
	GuardAttack.cancel(self)
	hold(self, nil)
end

return GuardAttack
