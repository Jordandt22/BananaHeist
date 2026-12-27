--!strict
-- What guards and customers can see: which players are up, and whether something is in the way.
-- People, staff-only areas and glass do not block a look. Glass does stop a baton or a bullet.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Detection = require(ReplicatedStorage.Shared.Detection)
local DetectionConfig = require(ReplicatedStorage.Shared.Config.DetectionConfig)
local MovementConfig = require(ReplicatedStorage.Shared.Config.MovementConfig)
local InjuryService = require(script.Parent.InjuryService)
local MovementService = require(script.Parent.MovementService)
local SuspicionService = require(script.Parent.SuspicionService)

local PASSED_TAGS = { "Guard", "Civilian", SuspicionService.ZONE_TAG }
local GLASS_TAG = "Glass"

export type Person = {
	player: Player,
	head: Vector3, -- lower while crouching
	root: BasePart,
	crouching: boolean,
}

local Sight = {}

local function createParams(): RaycastParams
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	return params
end

local look = createParams()
Sight.reach = createParams() -- for batons and bullets: everyone left out, glass in the way

-- Every player who can be caught. Also brings up to date what a look passes through, so call it
-- before a round of Sight.sees.
function Sight.readPeople(): { Person }
	local people: { Person } = {}
	local passed: { Instance } = {}
	for _, tag in PASSED_TAGS do
		for _, instance in CollectionService:GetTagged(tag) do
			table.insert(passed, instance)
		end
	end
	for _, player in Players:GetPlayers() do
		local character = player.Character
		if not character then
			continue
		end
		table.insert(passed, character)
		local humanoid = character:FindFirstChildOfClass("Humanoid")
		local root = character:FindFirstChild("HumanoidRootPart")
		local head = character:FindFirstChild("Head")
		if
			humanoid
			and humanoid.Health > 0
			and InjuryService.canBeCaught(player)
			and root
			and root:IsA("BasePart")
			and head
			and head:IsA("BasePart")
		then
			local crouching = MovementService.isCrouching(player)
			local drop = if crouching then MovementConfig.CrouchDrop else 0
			table.insert(people, {
				player = player,
				head = head.Position - Vector3.yAxis * drop,
				root = root,
				crouching = crouching,
			})
		end
	end
	Sight.reach.FilterDescendantsInstances = passed
	for _, glass in CollectionService:GetTagged(GLASS_TAG) do
		table.insert(passed, glass)
	end
	look.FilterDescendantsInstances = passed
	return people
end

-- Whether someone with this eye, looking that way, sees a player's head or body. `known` is for a guard
-- who already spotted this player: crouching does not help then.
function Sight.sees(
	eye: Vector3,
	direction: Vector3,
	person: Person,
	known: boolean,
	sightRange: number,
	halfAngleDegrees: number
): boolean
	local range = Detection.getSightRange(
		person.crouching,
		known,
		sightRange,
		DetectionConfig.CrouchRangeFactor
	)
	for _, place in { person.head, person.root.Position } do
		if
			Detection.isInCone(eye, direction, place, range, halfAngleDegrees)
			and Workspace:Raycast(eye, place - eye, look) == nil
		then
			return true
		end
	end
	return false
end

return Sight
