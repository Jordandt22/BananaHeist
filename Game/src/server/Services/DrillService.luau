--!strict
-- Drilling the vault door open: loud, and one player has to stay with the drill. It heats up; cooled too
-- late it stops and has to be started again. The door stays as far drilled as it was.
-- Spot: a part tagged "DrillSpot" on the door where the bit goes in, looking away from the door.
-- Drill model: ServerStorage.Props.Drill, its pivot in the grip and the bit pointing along its look
-- direction, with a part "Bit" that spins. Else a plain block.
-- Clients read the workspace attributes "DrillState" (Idle, Drilling, Overheated, Done), "DrillProgress"
-- (0 to 1), "DrillUserId" (who drills) and "DrillColdAt" (server time it was last cold, see DrillRules),
-- and the player attribute "Drilling".
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerStorage = game:GetService("ServerStorage")
local Workspace = game:GetService("Workspace")

local DrillConfig = require(ReplicatedStorage.Shared.Config.DrillConfig)
local DrillRules = require(ReplicatedStorage.Shared.DrillRules)
local StarConfig = require(ReplicatedStorage.Shared.Config.StarConfig)
local Bodies = require(script.Parent.Parent.Bodies)
local Characters = require(script.Parent.Parent.Characters)
local Held = require(script.Parent.Parent.Held)
local Pickups = require(script.Parent.Parent.Pickups)
local GuardService = require(script.Parent.GuardService)
local StarService = require(script.Parent.StarService)
local VaultService = require(script.Parent.VaultService)

export type State = "Idle" | "Drilling" | "Overheated" | "Done"
type Run = {
	player: Player,
	character: Model,
	root: BasePart,
	stand: Vector3,
	spot: Vector3,
	settleLeft: number, -- seconds; the player's own game needs a moment to follow to the spot
	coldAt: number, -- server time
	noiseLeft: number,
	drill: Model,
	coolPrompt: ProximityPrompt,
}

local SPOT_TAG = "DrillSpot"
local START_PROMPT = "StartDrill"
local COOL_PROMPT = "CoolDrill" -- DrillController shows it only to the driller, and only in time
local SETTLE_SECONDS = 0.5
local COOL_REACH = 15 -- studs; it is on the player's own body, so only the camera counts
local PROGRESS_STEPS = 100 -- in the attribute, so it does not send an update every frame

local DrillService = {}

local state: State = "Idle"
local progress = 0
local run: Run? = nil

local function updatePrompts()
	for _, spot in CollectionService:GetTagged(SPOT_TAG) do
		local prompt = spot:FindFirstChild(START_PROMPT)
		if prompt and prompt:IsA("ProximityPrompt") then
			local hot = state == "Overheated"
			prompt.ActionText = if hot then "Restart the drill" else "Drill"
			prompt.HoldDuration = if hot
				then DrillConfig.RestartSeconds
				else DrillConfig.StartSeconds
			prompt.Enabled = run == nil and not VaultService.isOpen()
		end
	end
end

local function setState(newState: State)
	state = newState
	Workspace:SetAttribute("DrillState", newState)
	Workspace:SetAttribute("DrillUserId", if run then run.player.UserId else nil)
	Workspace:SetAttribute("DrillColdAt", if run then run.coldAt else nil)
	updatePrompts()
end

local function setProgress(share: number)
	progress = share
	Workspace:SetAttribute(
		"DrillProgress",
		math.floor(share * PROGRESS_STEPS + 1e-6) / PROGRESS_STEPS
	)
end

local function createDrill(): Model
	local props = ServerStorage:FindFirstChild("Props")
	local template = props and props:FindFirstChild("Drill")
	if template and template:IsA("Model") and template.PrimaryPart then
		return template:Clone()
	end
	local part = Instance.new("Part")
	part.Size = Vector3.new(0.5, 0.5, 2)
	part.Color = Color3.fromRGB(240, 130, 30)
	part.Material = Enum.Material.SmoothPlastic
	local model = Instance.new("Model")
	model:SetAttribute("Placeholder", true)
	part.Parent = model
	model.PrimaryPart = part
	return model
end

-- In the player's hand, with the bit loose enough for clients to spin it.
local function hold(character: Model): Model?
	local drill = createDrill()
	drill.Name = "Drill"
	local body = drill.PrimaryPart :: BasePart
	local bit = drill:FindFirstChild("Bit")
	if bit and bit:IsA("BasePart") then
		local weld = Instance.new("Weld")
		weld.Name = "BitWeld"
		weld.Part0 = body
		weld.Part1 = bit
		weld.C0 = body.CFrame:ToObjectSpace(bit.CFrame)
		weld.Parent = bit
	end
	if Held.attach(drill, body.CFrame:ToObjectSpace(drill:GetPivot()), character) then
		return drill
	end
	drill:Destroy()
	return nil
end

local function stop(newState: State)
	local ended = run
	if ended then
		run = nil
		ended.player:SetAttribute("Drilling", nil)
		Bodies.setSteady(ended.character, ended.root, false)
		ended.drill:Destroy()
		ended.coolPrompt:Destroy()
	end
	setState(newState)
end

local function cool(player: Player)
	local current = run
	if not current or current.player ~= player then
		return
	end
	local now = Workspace:GetServerTimeNow()
	if DrillRules.canCool(now - current.coldAt, DrillConfig) then
		current.coldAt = now
		Workspace:SetAttribute("DrillColdAt", now)
	end
end

-- Where the player stands so that the bit reaches the door, or nil without a floor there.
local function findStand(spot: BasePart, humanoid: Humanoid, root: BasePart): CFrame?
	local out = spot.CFrame.LookVector
	local right = out:Cross(Vector3.yAxis) * -1 -- of someone who faces the door
	local place = spot.Position + out * DrillConfig.StandBack - right * DrillConfig.StandLeft
	local floor = Characters.findFloor(place)
	if not floor then
		return nil
	end
	local position = floor + Vector3.yAxis * (humanoid.HipHeight + root.Size.Y / 2)
	return CFrame.lookAt(position, position - out)
end

local function start(player: Player, spot: BasePart)
	local character = player.Character
	local humanoid, root = Characters.getParts(character)
	local stand = if humanoid and root then findStand(spot, humanoid, root) else nil
	if not (character and humanoid and root and stand) then
		return
	end
	humanoid:UnequipTools() -- the drill needs that hand
	local drill = hold(character)
	if not drill then
		return
	end
	root.AssemblyLinearVelocity = Vector3.zero
	root.CFrame = stand
	Bodies.setSteady(character, root, true) -- or a teammate who stands there pushes them off

	local coolPrompt = Pickups.addPrompt(root, {
		name = COOL_PROMPT,
		action = "Cool it!",
		object = "Drill",
		seconds = 0,
		reach = COOL_REACH,
	})
	coolPrompt.Exclusivity = Enum.ProximityPromptExclusivity.AlwaysShow
	coolPrompt.Triggered:Connect(cool)

	run = {
		player = player,
		character = character,
		root = root,
		stand = stand.Position,
		spot = spot.Position,
		settleLeft = SETTLE_SECONDS,
		coldAt = Workspace:GetServerTimeNow(),
		noiseLeft = 0,
		drill = drill,
		coolPrompt = coolPrompt,
	}
	player:SetAttribute("Drilling", true)
	StarService.raiseTo(StarConfig.DrillStars)
	setState("Drilling")
end

-- Whether the driller is still at it: in place, with nothing else in hand.
local function isStaying(current: Run): boolean
	return current.player:GetAttribute("HoldingWeapon") ~= true
		and (
			current.settleLeft > 0
			or Characters.getDistance(current.player, current.stand) <= DrillConfig.StayDistance
		)
end

local function step(current: Run, dt: number)
	current.settleLeft -= dt
	if
		VaultService.isOpen() -- with the keycard
		or Workspace:GetAttribute("HeistState") ~= "Playing"
		or not isStaying(current)
	then
		stop("Idle")
		return
	end
	if DrillRules.hasOverheated(Workspace:GetServerTimeNow() - current.coldAt, DrillConfig) then
		stop("Overheated")
		return
	end
	setProgress(DrillRules.advance(progress, dt, DrillConfig))
	if progress >= 1 then
		VaultService.open()
		stop("Done")
		return
	end
	current.noiseLeft -= dt
	if current.noiseLeft <= 0 then
		current.noiseLeft = DrillConfig.NoiseSeconds
		GuardService.hear(current.spot, DrillConfig.NoiseRange)
	end
end

local function addSpot(spot: Instance)
	if not spot:IsA("BasePart") then
		warn(`DrillSpot {spot:GetFullName()} is not a part`)
		return
	end
	local prompt = Pickups.addPrompt(spot, {
		name = START_PROMPT,
		action = "Drill",
		object = "Vault",
		seconds = DrillConfig.StartSeconds,
		reach = DrillConfig.Reach,
	})
	prompt.Triggered:Connect(function(player)
		if
			run == nil
			and not VaultService.isOpen()
			and Workspace:GetAttribute("HeistState") == "Playing"
			and Pickups.canReach(player, spot.Position, DrillConfig.Reach)
			and Pickups.hasClearLine(player, spot.Position, spot)
		then
			start(player, spot)
		end
	end)
	updatePrompts()
end

-- For testing: the door almost through.
function DrillService.skip()
	setProgress(math.max(progress, 0.9))
end

-- An untouched door (a new heist).
function DrillService.reset()
	setProgress(0)
	stop("Idle")
end

function DrillService.init()
	DrillService.reset()
	CollectionService:GetInstanceAddedSignal(SPOT_TAG):Connect(addSpot)
	for _, spot in CollectionService:GetTagged(SPOT_TAG) do
		addSpot(spot)
	end
	Workspace:GetAttributeChangedSignal("VaultOpen"):Connect(function()
		if state == "Overheated" and VaultService.isOpen() then
			setState("Idle") -- opened with the keycard, so nobody restarts it
		end
		updatePrompts()
	end)
	Pickups.onLost(function(player)
		if run and run.player == player then
			stop("Idle")
		end
	end)
	RunService.Heartbeat:Connect(function(dt)
		if run then
			step(run, dt)
		end
	end)
end

return DrillService
