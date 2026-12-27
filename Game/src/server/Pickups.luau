--!strict
-- What the bags and the keycard share: buttons, who can reach them, wearing them and losing them.
local Players = game:GetService("Players")
local Workspace = game:GetService("Workspace")

local Characters = require(script.Parent.Characters)
local InjuryService = require(script.Parent.Services.InjuryService)

local RANGE_LEEWAY = 3 -- the server sees players a moment late

local Pickups = {}

local onFloor: { [Model]: boolean } = {}

export type Button = {
	name: string,
	action: string,
	object: string,
	seconds: number,
	reach: number,
}

function Pickups.addPrompt(parent: Instance, button: Button): ProximityPrompt
	local prompt = Instance.new("ProximityPrompt")
	prompt.Style = Enum.ProximityPromptStyle.Custom -- drawn by client/Ui/ActionPrompts
	prompt.Name = button.name
	prompt.ActionText = button.action
	prompt.ObjectText = button.object
	prompt.HoldDuration = button.seconds
	prompt.MaxActivationDistance = button.reach
	prompt.RequiresLineOfSight = false
	prompt.Parent = parent
	return prompt
end

-- Whether the player is on their feet and near enough, during a heist.
function Pickups.canReach(player: Player, position: Vector3, reach: number): boolean
	local humanoid = Characters.getParts(player.Character)
	return humanoid ~= nil
		and Workspace:GetAttribute("HeistState") == "Playing"
		and humanoid.Health > 0
		and not InjuryService.isDown(player)
		and Characters.getDistance(player, position) <= reach + RANGE_LEEWAY
end

-- Whether no wall stands between the player and something. Players never block it.
function Pickups.hasClearLine(player: Player, position: Vector3, target: Instance): boolean
	local _, root = Characters.getParts(player.Character)
	if not root then
		return false
	end
	local ignore: { Instance } = { target }
	for _, other in Players:GetPlayers() do
		if other.Character then
			table.insert(ignore, other.Character)
		end
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignore
	params.CollisionGroup = "Player" -- does not touch people who lie down
	params.RespectCanCollide = true
	return Workspace:Raycast(root.Position, position - root.Position, params) == nil
end

-- A carried or dropped thing never blocks anyone, and never hides a player from a guard.
function Pickups.setPhysics(item: Model, anchored: boolean)
	for _, part in item:GetDescendants() do
		if part:IsA("BasePart") then
			part.Anchored = anchored
			part.CanCollide = false
			part.CanQuery = false
			part.CanTouch = false
			part.Massless = true
		end
	end
end

-- Fastens an item to the back of a character. False when there is no back to fasten it to.
-- An Attachment "WornSpot" in the item's PrimaryPart says how it hangs: that point touches the back, with
-- the attachment's axes as the character's (-Z ahead, Y up). Without one it hangs straight.
function Pickups.wearOnBack(item: Model, character: Model): boolean
	local back = character:FindFirstChild("UpperTorso")
	local handle = item.PrimaryPart
	if not (back and back:IsA("BasePart") and handle) then
		return false
	end
	Pickups.setPhysics(item, false)
	for _, part in item:GetDescendants() do
		if part:IsA("BasePart") then
			part.CollisionGroup = back.CollisionGroup
		end
	end
	local spot = back:FindFirstChild("BodyBackAttachment") -- standard on R15 characters
	local surface = if spot and spot:IsA("Attachment")
		then spot.Position
		else Vector3.zAxis * back.Size.Z / 2
	local worn = handle:FindFirstChild("WornSpot")
	if worn and worn:IsA("Attachment") then
		local place = back.CFrame * CFrame.new(surface) * worn.CFrame:Inverse()
		item:PivotTo(place * handle.CFrame:ToObjectSpace(item:GetPivot()))
	else
		item:PivotTo(back.CFrame * CFrame.new(surface + Vector3.zAxis * handle.Size.Z / 2))
	end
	for _, part in item:GetDescendants() do
		if part:IsA("BasePart") then
			local weld = Instance.new("WeldConstraint")
			weld.Part0 = back
			weld.Part1 = part
			weld.Parent = part
		end
	end
	item.Parent = character
	return true
end

-- The floor beside a player, or nil off the map.
function Pickups.findFloorBeside(player: Player, side: Vector3): Vector3?
	local _, root = Characters.getParts(player.Character)
	return if root
		then Characters.findFloor(root.CFrame:PointToWorldSpace(side)) or Characters.findFloor(
			root.Position
		)
		else nil
end

function Pickups.putOnFloor(item: Model, floor: Vector3)
	local handle = item.PrimaryPart :: BasePart
	Pickups.setPhysics(item, true)
	item:PivotTo(CFrame.new(floor + Vector3.yAxis * handle.Size.Y / 2))
	item.Parent = Workspace
	onFloor[item] = true
	item.Destroying:Once(function()
		onFloor[item] = nil
	end)
end

-- Whatever lies on something that is gone now drops to the floor below.
function Pickups.settle()
	for item in onFloor do
		local handle = item.PrimaryPart
		local floor = handle and item.Parent == Workspace and Characters.findFloor(handle.Position)
		if handle and floor then
			item:PivotTo(
				item:GetPivot() + Vector3.yAxis * (floor.Y + handle.Size.Y / 2 - handle.Position.Y)
			)
		end
	end
end

-- Calls drop for any player who is knocked down, dies, changes character or leaves.
function Pickups.onLost(drop: (Player) -> ())
	local function onPlayer(player: Player)
		player.CharacterAdded:Connect(function(character)
			local humanoid = character:WaitForChild("Humanoid", 10)
			if humanoid and humanoid:IsA("Humanoid") then
				humanoid.Died:Connect(function()
					drop(player)
				end)
			end
		end)
		player.CharacterRemoving:Connect(function()
			drop(player)
		end)
	end
	Players.PlayerAdded:Connect(onPlayer)
	for _, player in Players:GetPlayers() do
		onPlayer(player)
	end
	Players.PlayerRemoving:Connect(drop)
	InjuryService.Changed:Connect(function()
		for _, player in Players:GetPlayers() do
			if InjuryService.isDown(player) then
				drop(player)
			end
		end
	end)
end

return Pickups
