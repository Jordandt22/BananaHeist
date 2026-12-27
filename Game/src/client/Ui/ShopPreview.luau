--!strict
-- The shop's preview: a copy of your own monkey wearing what is picked with the rest of its outfit, or
-- your banana gun in the picked skin. For anything else, and when there is nothing to copy, a picture.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ShopConfig = require(ReplicatedStorage.Shared.Config.ShopConfig)
local Cosmetics = require(ReplicatedStorage.Shared.Cosmetics)
local Build = require(script.Parent.Build)
local Icons = require(script.Parent.Icons)
local Theme = require(script.Parent.Theme)

local GUN_SLOT = "GunSkin"
local GUN_TAG = "BananaGun"
local FIELD_OF_VIEW = 25
local MARGIN = 1.12 -- room around it
local MONKEY_TURN = math.rad(20) -- a little from the side
local GUN_TURN = math.rad(70)
-- These would run, sound or show up somewhere else.
local LEAVE_OUT = { "BaseScript", "Sound", "BillboardGui", "Highlight", "ParticleEmitter", "Tool" }

export type Preview = {
	frame: Frame,
	show: (slot: ShopConfig.Slot, item: ShopConfig.Item) -> (),
	clear: () -> (),
}

local ShopPreview = {}

local function copy(source: Instance): Instance?
	local before = source.Archivable
	source.Archivable = true
	local clone = source:Clone()
	source.Archivable = before
	if not clone then
		return nil
	end
	local all = clone:GetDescendants()
	table.insert(all, clone)
	for _, part in all do
		for _, tag in part:GetTags() do
			part:RemoveTag(tag) -- or the game takes it for the real one
		end
		if part:IsA("BasePart") then
			part.Anchored = true
		end
	end
	return clone
end

local function copyMonkey(character: Model): Model?
	local monkey = copy(character) :: Model?
	for _, part in if monkey then monkey:GetDescendants() else {} do
		for _, className in LEAVE_OUT do
			if part:IsA(className) then
				part:Destroy()
				break
			end
		end
	end
	return monkey
end

local function findGun(player: Player): Instance?
	for _, place in { player.Character :: Instance?, player:FindFirstChildOfClass("Backpack") } do
		for _, tool in if place then place:GetChildren() else {} do
			if tool:HasTag(GUN_TAG) then
				return tool
			end
		end
	end
	return nil
end

-- What you wear on your body, with this item in its slot.
local function getOutfit(player: Player, pickedSlot: string, pickedItem: string): { string }
	local ids: { string } = {}
	for _, slot in ShopConfig.Slots do
		if slot.Id == pickedSlot then
			table.insert(ids, pickedItem)
		elseif slot.Worn and slot.Id ~= GUN_SLOT then
			for _, item in slot.Items do
				if player:GetAttribute("Item_" .. item.Id) == "Worn" then
					table.insert(ids, item.Id)
				end
			end
		end
	end
	return ids
end

function ShopPreview.create(size: Vector2, properties: Build.Properties): Preview
	local player = Players.LocalPlayer
	local frame = Build.make("Frame", properties, { Build.corner(10), Build.edge() })
	frame.Name = "Preview"
	frame.Size = UDim2.fromOffset(size.X, size.Y)
	local aspect = size.X / size.Y
	frame.BackgroundColor3 = Theme.Slot
	frame.BackgroundTransparency = Theme.SlotTransparency
	local picture = Build.icon(Icons.Bazooka, 96, nil, {
		Name = "Picture",
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Parent = frame,
	})
	local camera = Instance.new("Camera")
	camera.FieldOfView = FIELD_OF_VIEW
	local view = Build.make("ViewportFrame", {
		Name = "View",
		Ambient = Color3.fromRGB(190, 190, 200),
		BackgroundTransparency = 1,
		CurrentCamera = camera,
		LightColor = Color3.new(1, 1, 1),
		LightDirection = Vector3.new(-1, -1.2, -0.6),
		Size = UDim2.fromScale(1, 1),
		Parent = frame,
	}, { camera })
	local world = Instance.new("WorldModel")
	world.Parent = view

	local monkey: Model? = nil
	local monkeyOf: Model? = nil

	-- Fills the view with it, seen from `turn` beside its front.
	local function lookAt(front: CFrame, center: Vector3, extents: Vector3, turn: number)
		local across = math.max(extents.X, extents.Z)
		local half = math.max(extents.Y, across / aspect) / 2 * MARGIN
		local away = half / math.tan(math.rad(FIELD_OF_VIEW / 2)) + across / 2
		local direction = (front.Rotation * CFrame.Angles(0, turn, 0)).LookVector
		camera.CFrame = CFrame.lookAt(center + direction * away, center)
	end

	local function clear()
		world:ClearAllChildren()
		monkey, monkeyOf = nil, nil
	end

	local function showGun(id: string): boolean
		local source = findGun(player)
		local gun = if source then copy(source) else nil
		local handle = gun and gun:FindFirstChild("Handle")
		if not (gun and gun:IsA("Tool") and handle and handle:IsA("BasePart")) then
			return false
		end
		Cosmetics.paintGun(gun, id)
		gun.Parent = world
		lookAt(handle.CFrame, handle.Position, handle.Size, GUN_TURN)
		return true
	end

	local function showMonkey(slotId: string, id: string): boolean
		-- In the menu you have no monkey yet; there the server leaves one to copy.
		local character = player.Character or ReplicatedStorage:FindFirstChild("ShopMonkey")
		if not (character and character:IsA("Model")) then
			return false
		end
		if monkeyOf ~= character then
			clear()
			monkey = copyMonkey(character)
			monkeyOf = character
		end
		local root = if monkey then monkey:FindFirstChild("HumanoidRootPart") else nil
		if not (monkey and root and root:IsA("BasePart")) then
			return false
		end
		Cosmetics.wear(monkey, getOutfit(player, slotId, id))
		monkey.Parent = world
		local box, extents = monkey:GetBoundingBox()
		lookAt(root.CFrame, box.Position, extents, MONKEY_TURN)
		return true
	end

	local function show(slot: ShopConfig.Slot, item: ShopConfig.Item)
		local shown = false
		if slot.Id == GUN_SLOT then
			clear()
			shown = showGun(item.Id)
		elseif slot.Worn then
			shown = showMonkey(slot.Id, item.Id)
		end
		if not shown then
			clear()
			Icons.apply(picture, Icons.getShop(slot.Id, item.Id))
		end
		view.Visible = shown
		picture.Visible = not shown
	end

	return { frame = frame, show = show, clear = clear }
end

return ShopPreview
