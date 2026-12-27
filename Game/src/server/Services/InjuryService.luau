--!strict
-- Players' health, knocking them down and letting a teammate help them up. Nobody dies.
-- Clients read the player attributes "Health" and "Down".
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local HealthConfig = require(ReplicatedStorage.Shared.Config.HealthConfig)
local InjuryConfig = require(ReplicatedStorage.Shared.Config.InjuryConfig)
local Bodies = require(script.Parent.Parent.Bodies)
local Characters = require(script.Parent.Parent.Characters)
local CombatRules = require(script.Parent.CombatRules)
local InjuryRules = require(script.Parent.InjuryRules)

local PROMPT_NAME = "HelpUp"
local RANGE_LEEWAY = 3 -- the server sees players a moment late

local InjuryService = {}

local changed = Instance.new("BindableEvent")
InjuryService.Changed = changed.Event -- someone went down, got up or left

local standingAt: { [Player]: CFrame } = {} -- where each player who is down stood
local safeUntil: { [Player]: number } = {}
local healths: { [Player]: number } = {}
local dodgingUntil: { [Player]: number } = {}

local function setHealth(player: Player, health: number)
	healths[player] = health
	player:SetAttribute("Health", health)
end

-- Clients show who is helping and how far along it is. Only for show: helping up is checked when the
-- button has been held long enough.
local function setHelper(player: Player, helper: Player?)
	player:SetAttribute("HelpStartedAt", if helper then Workspace:GetServerTimeNow() else nil)
	player:SetAttribute("HelpedBy", if helper then helper.UserId else nil)
end

local function addPrompt(player: Player, root: BasePart)
	local function canHelp(helper: Player): boolean
		return InjuryRules.canHelp({
			samePlayer = helper == player,
			helperDown = InjuryService.isDown(helper),
			targetDown = InjuryService.isDown(player),
			distance = Characters.getDistance(helper, root.Position),
			range = InjuryConfig.HelpUpRange + RANGE_LEEWAY,
		})
	end
	local prompt = Instance.new("ProximityPrompt")
	prompt.Style = Enum.ProximityPromptStyle.Custom -- drawn by client/Ui/ActionPrompts
	prompt.Name = PROMPT_NAME
	prompt.ActionText = "Help up"
	prompt.ObjectText = player.DisplayName
	-- Not the bag key: a dropped bag often lies next to the player.
	prompt.KeyboardKeyCode = Enum.KeyCode.F
	prompt.GamepadKeyCode = Enum.KeyCode.ButtonY
	prompt.UIOffset = Vector2.new(0, -80)
	prompt.HoldDuration = InjuryConfig.HelpUpSeconds
	prompt.MaxActivationDistance = InjuryConfig.HelpUpRange
	prompt.RequiresLineOfSight = false
	prompt.Triggered:Connect(function(helper)
		if canHelp(helper) then
			InjuryService.helpUp(player)
		end
	end)
	prompt.PromptButtonHoldBegan:Connect(function(helper)
		if player:GetAttribute("HelpedBy") == nil and canHelp(helper) then
			setHelper(player, helper)
		end
	end)
	prompt.PromptButtonHoldEnded:Connect(function(helper)
		if player:GetAttribute("HelpedBy") == helper.UserId then
			setHelper(player, nil)
		end
	end)
	prompt.Parent = root
end

local function layDown(
	player: Player,
	humanoid: Humanoid,
	root: BasePart,
	standing: CFrame,
	from: Vector3?
)
	humanoid:UnequipTools()
	Bodies.layDown(humanoid, root, standing, from)
	addPrompt(player, root)
end

function InjuryService.isDown(player: Player): boolean
	return standingAt[player] ~= nil
end

-- Nobody gets hurt outside a heist, while down, or just after getting up.
function InjuryService.canBeCaught(player: Player): boolean
	return Workspace:GetAttribute("HeistState") == "Playing"
		and not InjuryService.isDown(player)
		and os.clock() >= (safeUntil[player] or 0)
end

-- For a moment batons and bullets miss this player.
function InjuryService.dodge(player: Player, seconds: number)
	dodgingUntil[player] = os.clock() + seconds
end

-- Whether a baton or bullet hits now. Someone who dodges can still be seen and chased.
function InjuryService.canBeHit(player: Player): boolean
	return InjuryService.canBeCaught(player) and os.clock() >= (dodgingUntil[player] or 0)
end

-- `from` is where the hit came from.
function InjuryService.knockDown(player: Player, from: Vector3?)
	local humanoid, root = Characters.getParts(player.Character)
	if not (humanoid and root and humanoid.Health > 0 and InjuryService.canBeCaught(player)) then
		return
	end
	local standing = Bodies.getStanding(root)
	standingAt[player] = standing
	setHealth(player, 0)
	player:SetAttribute("Down", true)
	layDown(player, humanoid, root, standing, from)
	changed:Fire()
end

-- Takes health; without any left the player goes down.
function InjuryService.hurt(player: Player, damage: number, from: Vector3?)
	if not InjuryService.canBeCaught(player) then
		return
	end
	local health = CombatRules.afterHit(healths[player] or HealthConfig.PlayerHealth, damage)
	if health > 0 then
		setHealth(player, health)
	else
		InjuryService.knockDown(player, from)
	end
end

function InjuryService.helpUp(player: Player)
	local standing = standingAt[player]
	if not standing then
		return
	end
	standingAt[player] = nil
	safeUntil[player] = os.clock() + InjuryConfig.SafeSeconds
	setHealth(player, HealthConfig.PlayerHealth * HealthConfig.ReviveShare)
	player:SetAttribute("Down", nil)
	setHelper(player, nil)

	local humanoid, root = Characters.getParts(player.Character)
	if humanoid and root then
		local prompt = root:FindFirstChild(PROMPT_NAME)
		if prompt then
			prompt:Destroy()
		end
		Bodies.standUp(humanoid, root, standing)
	end
	changed:Fire()
end

-- Everyone back up at the spawn (a new heist).
function InjuryService.reset()
	table.clear(standingAt)
	table.clear(safeUntil)
	for _, player in Players:GetPlayers() do
		setHealth(player, HealthConfig.PlayerHealth)
		player:SetAttribute("Down", nil)
		setHelper(player, nil)
		task.spawn(function()
			player:LoadCharacterAsync()
		end)
	end
end

local function onPlayer(player: Player)
	setHealth(player, HealthConfig.PlayerHealth)
	-- Resetting your character does not get you up: the new one lies where the old one did.
	player.CharacterAdded:Connect(function(character)
		local humanoid = character:WaitForChild("Humanoid", 10)
		local root = character:WaitForChild("HumanoidRootPart", 10)
		if not character:IsDescendantOf(Workspace) then
			character.AncestryChanged:Wait()
		end
		local standing = standingAt[player]
		if
			standing
			and player.Character == character
			and humanoid
			and humanoid:IsA("Humanoid")
			and root
			and root:IsA("BasePart")
		then
			root.CFrame = standing
			layDown(player, humanoid, root, standing)
		end
	end)
end

function InjuryService.init()
	Players.PlayerAdded:Connect(onPlayer)
	for _, player in Players:GetPlayers() do
		onPlayer(player)
	end
	Players.PlayerRemoving:Connect(function(player)
		standingAt[player] = nil
		safeUntil[player] = nil
		healths[player] = nil
		dodgingUntil[player] = nil
		for _, other in Players:GetPlayers() do
			if other:GetAttribute("HelpedBy") == player.UserId then
				setHelper(other, nil)
			end
		end
		task.defer(changed.Fire, changed) -- after they have left the player list
	end)
end

return InjuryService
