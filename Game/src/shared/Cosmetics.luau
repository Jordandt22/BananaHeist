--!strict
-- Puts cosmetics on a character and a skin on a banana gun. The server does it for everyone to see; the
-- shop's preview can do it to a copy.
-- Item: ReplicatedStorage.Cosmetics.<item Id>, a Model. Each part directly in it is named after the body
-- part it sits on (Head, UpperTorso, LeftFoot...) and holds an Attachment "Body" where the middle of
-- that body part is. Smaller parts go inside one of those and need no joints.
-- Gun skin: ReplicatedStorage.GunSkins.<item Id>, a SurfaceAppearance for the gun's Handle.
-- Whatever is missing there gets a plain stand-in.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CosmeticStandIns = require(script.Parent.CosmeticStandIns)

local OUTFIT_NAME = "Cosmetics"
local PLAIN_NAME = "PlainLook" -- keeps the gun's own look while it has a skin

local Cosmetics = {}

local function find(folderName: string, id: string): Instance?
	local folder = ReplicatedStorage:FindFirstChild(folderName)
	return if folder then folder:FindFirstChild(id) else nil
end

-- Also moves the part there itself: a preview does not work out joints.
local function join(part: BasePart, to: BasePart, offset: CFrame)
	part.CFrame = to.CFrame * offset
	local weld = Instance.new("Weld")
	weld.Part0 = to
	weld.Part1 = part
	weld.C0 = offset
	weld.Parent = part
end

local function fasten(item: Model, character: Model)
	for _, part in item:GetDescendants() do
		if part:IsA("BasePart") then
			part.Anchored = false
			part.CanCollide = false
			part.CanQuery = false
			part.CanTouch = false
			part.Massless = true
		end
	end
	for _, part in item:GetChildren() do
		local body = character:FindFirstChild(part.Name)
		if not (part:IsA("BasePart") and body and body:IsA("BasePart")) then
			continue
		end
		local before = part.CFrame
		local spot = part:FindFirstChild("Body")
		part.Name = "Worn" .. part.Name -- two parts named Head confuse the animations
		join(
			part,
			body,
			if spot and spot:IsA("Attachment") then spot.CFrame:Inverse() else CFrame.identity
		)
		for _, small in part:GetDescendants() do
			if small:IsA("BasePart") then
				join(small, part, before:ToObjectSpace(small.CFrame))
			end
		end
	end
end

-- Takes off everything the character wears and puts these items on.
function Cosmetics.wear(character: Model, ids: { string })
	local old = character:FindFirstChild(OUTFIT_NAME)
	if old then
		old:Destroy()
	end
	if #ids == 0 then
		return
	end
	local outfit = Instance.new("Model")
	outfit.Name = OUTFIT_NAME
	for _, id in ids do
		local template = find("Cosmetics", id)
		local item = if template and template:IsA("Model")
			then template:Clone()
			else CosmeticStandIns.create(id, character)
		if item then
			item.Name = id
			fasten(item, character)
			item.Parent = outfit
		end
	end
	outfit.Parent = character
end

local function putBackPlain(handle: Instance)
	local plain = handle:FindFirstChild(PLAIN_NAME)
	if not plain then
		return
	end
	local skin = handle:FindFirstChildOfClass("SurfaceAppearance")
	if skin then
		skin:Destroy()
	end
	local own = plain:FindFirstChildOfClass("SurfaceAppearance")
	if own then
		own.Parent = handle
	end
	plain:Destroy()
end

-- Gives a banana gun this skin, or its own look again without one.
function Cosmetics.paintGun(gun: Tool, id: string?)
	local handle = gun:FindFirstChild("Handle")
	if not handle then
		return
	end
	putBackPlain(handle)
	local own = handle:FindFirstChildOfClass("SurfaceAppearance")
	if not (id and own) then
		return
	end
	local template = find("GunSkins", id)
	local skin: SurfaceAppearance
	if template and template:IsA("SurfaceAppearance") then
		skin = template:Clone()
	else
		skin = own:Clone()
		skin.Color = CosmeticStandIns.getTint(id) or own.Color
	end
	local plain = Instance.new("Folder")
	plain.Name = PLAIN_NAME
	own.Parent = plain
	plain.Parent = handle
	skin.Parent = handle
end

return Cosmetics
