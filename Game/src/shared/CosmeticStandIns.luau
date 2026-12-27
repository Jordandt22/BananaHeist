--!strict
-- Plain shapes to wear until the real models are there. The gun skins are only a tint.
type Piece = {
	body: string, -- the body part it sits on
	size: Vector3,
	offset: CFrame, -- from the middle of that body part; the monkey looks along -Z
	color: string,
	shape: Enum.PartType?,
}

local HEAD_HEIGHT = 1.79 -- of the monkey these sizes were made for
local UPRIGHT = CFrame.Angles(0, 0, math.pi / 2) -- a cylinder lies on its side by itself
local CYLINDER, BALL = Enum.PartType.Cylinder, Enum.PartType.Ball

-- A round piece on the head: how wide, how high, and the height of its middle.
local function onHead(width: number, height: number, y: number, color: string): Piece
	return {
		body = "Head",
		size = Vector3.new(height, width, width),
		offset = CFrame.new(0, y, 0.1) * UPRIGHT,
		color = color,
		shape = CYLINDER,
	}
end

local function onFeet(size: Vector3, y: number, color: string): { Piece }
	local offset = CFrame.new(0, y, 0)
	return {
		{ body = "LeftFoot", size = size, offset = offset, color = color },
		{ body = "RightFoot", size = size, offset = offset, color = color },
	}
end

local PIECES: { [string]: { Piece } } = {
	Fedora = { onHead(2, 0.1, 0.72, "#6b4a2f"), onHead(1.3, 0.55, 1, "#6b4a2f") },
	TopHat = { onHead(1.8, 0.1, 0.72, "#1d1d26"), onHead(1.2, 1, 1.25, "#1d1d26") },
	PropellerCap = {
		onHead(1.4, 0.4, 0.85, "#e04545"),
		{
			body = "Head",
			size = Vector3.new(1.3, 0.06, 0.2),
			offset = CFrame.new(0, 1.2, 0.1),
			color = "#ffd23f",
		},
	},
	Sunglasses = {
		{
			body = "Head",
			size = Vector3.new(1.3, 0.34, 0.1),
			offset = CFrame.new(0, -0.13, -0.85),
			color = "#15151c",
		},
	},
	FakeMoustache = {
		{
			body = "Head",
			size = Vector3.new(0.8, 0.16, 0.12),
			offset = CFrame.new(0, -0.32, -0.92),
			color = "#2b1a10",
		},
	},
	GoldChain = {
		{
			body = "UpperTorso",
			size = Vector3.new(0.8, 0.1, 0.1),
			offset = CFrame.new(0, 0.35, -0.42),
			color = "#ffc83d",
		},
		{
			body = "UpperTorso",
			size = Vector3.one * 0.26,
			offset = CFrame.new(0, 0.15, -0.46),
			color = "#ffc83d",
			shape = BALL,
		},
	},
	BowTie = {
		{
			body = "UpperTorso",
			size = Vector3.new(0.6, 0.26, 0.14),
			offset = CFrame.new(0, 0.38, -0.42),
			color = "#d83a3a",
		},
	},
	Boots = onFeet(Vector3.new(0.86, 0.6, 1.14), 0.1, "#4a3020"),
	Sneakers = onFeet(Vector3.new(0.86, 0.44, 1.14), 0.02, "#f4f4f4"),
}

local TINTS: { [string]: Color3 } = {
	GoldGun = Color3.fromHex("#ffb02e"),
	GreenGun = Color3.fromHex("#7be05a"),
	OverripeGun = Color3.fromHex("#8a6238"),
}

local CosmeticStandIns = {}

-- Sized to fit this character.
function CosmeticStandIns.create(id: string, character: Model): Model?
	local pieces = PIECES[id]
	if not pieces then
		return nil
	end
	local item = Instance.new("Model")
	item:SetAttribute("Placeholder", true)
	for _, piece in pieces do
		local part = Instance.new("Part")
		part.Name = piece.body
		part.Shape = piece.shape or Enum.PartType.Block
		part.Size = piece.size
		part.Color = Color3.fromHex(piece.color)
		part.Material = Enum.Material.SmoothPlastic
		local spot = Instance.new("Attachment")
		spot.Name = "Body"
		spot.CFrame = piece.offset:Inverse()
		spot.Parent = part
		part.Parent = item
	end
	local head = character:FindFirstChild("Head")
	if head and head:IsA("BasePart") then
		item:ScaleTo(head.Size.Y / HEAD_HEIGHT)
	end
	return item
end

function CosmeticStandIns.getTint(id: string): Color3?
	return TINTS[id]
end

return CosmeticStandIns
