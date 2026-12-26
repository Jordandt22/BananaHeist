--!strict
-- Knocks players down and lets a teammate help them up. Nobody dies.
-- Clients read the player attribute "Down". Lying flat on the floor is a placeholder.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local InjuryConfig = require(ReplicatedStorage.Shared.Config.InjuryConfig)
local Bodies = require(script.Parent.Parent.Bodies)
local Characters = require(script.Parent.Parent.Characters)
local InjuryRules = require(script.Parent.InjuryRules)

local PROMPT_NAME = "HelpUp"
local RANGE_LEEWAY = 3 -- the server sees players a moment late

local InjuryService = {}

local changed = Instance.new("BindableEvent")
InjuryService.Changed = changed.Event -- someone went down, got up or left

local standingAt: { [Player]: CFrame } = {} -- where each player who is down stood
local safeUntil: { [Player]: number } = {}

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

local function layDown(player: Player, humanoid: Humanoid, root: BasePart, standing: CFrame)
	humanoid:UnequipTools()
	Bodies.layDown(humanoid, root, standing)
	addPrompt(player, root)
end

function InjuryService.isDown(player: Player): boolean
	return standingAt[player] ~= nil
end

-- Guards leave alone players who are down or only just got up.
function InjuryService.canBeCaught(player: Player): boolean
	return not InjuryService.isDown(player) and os.clock() >= (safeUntil[player] or 0)
end

function InjuryService.knockDown(player: Player)
	local humanoid, root = Characters.getParts(player.Character)
	if not (humanoid and root and humanoid.Health > 0 and InjuryService.canBeCaught(player)) then
		return
	end
	local standing = Bodies.getStanding(root)
	standingAt[player] = standing
	player:SetAttribute("Down", true)
	layDown(player, humanoid, root, standing)
	changed:Fire()
end

function InjuryService.helpUp(player: Player)
	local standing = standingAt[player]
	if not standing then
		return
	end
	standingAt[player] = nil
	safeUntil[player] = os.clock() + InjuryConfig.SafeSeconds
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
		player:SetAttribute("Down", nil)
		setHelper(player, nil)
		task.spawn(function()
			player:LoadCharacterAsync()
		end)
	end
end

local function onPlayer(player: Player)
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
		for _, other in Players:GetPlayers() do
			if other:GetAttribute("HelpedBy") == player.UserId then
				setHelper(other, nil)
			end
		end
		task.defer(changed.Fire, changed) -- after they have left the player list
	end)
end

return InjuryService
