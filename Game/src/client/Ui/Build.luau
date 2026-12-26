--!strict
-- The pieces every screen is made of: panels, text, icons, block bars and the hold circle.
local GuiService = game:GetService("GuiService")

local Icons = require(script.Parent.Icons)
local Theme = require(script.Parent.Theme)

local BLOCKS = 10

local Build = {}

export type Properties = { [string]: any }
export type Meter = { frame: Frame, set: (share: number) -> () }

-- Makes an instance, sets its properties and puts the children in it.
function Build.make(className: string, properties: Properties, children: { Instance }?): any
	local instance = Instance.new(className) :: any
	for name, value in properties do
		if name ~= "Parent" then
			instance[name] = value
		end
	end
	for _, child in children or {} do
		child.Parent = instance
	end
	instance.Parent = properties.Parent
	return instance
end

function Build.corner(radius: number): UICorner
	return Build.make("UICorner", { CornerRadius = UDim.new(0, radius) })
end

function Build.circle(): UICorner
	return Build.make("UICorner", { CornerRadius = UDim.new(0.5, 0) })
end

-- The thin light edge of a panel.
function Build.edge(): UIStroke
	return Build.make("UIStroke", {
		ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
		BorderStrokePosition = Enum.BorderStrokePosition.Inner,
		Color = Theme.Line,
		Transparency = Theme.LineTransparency,
		Thickness = 1,
	})
end

function Build.padding(x: number, y: number): UIPadding
	return Build.make("UIPadding", {
		PaddingLeft = UDim.new(0, x),
		PaddingRight = UDim.new(0, x),
		PaddingTop = UDim.new(0, y),
		PaddingBottom = UDim.new(0, y),
	})
end

function Build.list(direction: Enum.FillDirection, gap: number): UIListLayout
	return Build.make("UIListLayout", {
		FillDirection = direction,
		Padding = UDim.new(0, gap),
		SortOrder = Enum.SortOrder.LayoutOrder,
		VerticalAlignment = if direction == Enum.FillDirection.Horizontal
			then Enum.VerticalAlignment.Center
			else Enum.VerticalAlignment.Top,
	})
end

-- An invisible box that grows around its children.
function Build.group(properties: Properties, children: { Instance }?): Frame
	local all: Properties =
		{ BackgroundTransparency = 1, AutomaticSize = Enum.AutomaticSize.XY, Size = UDim2.new() }
	for name, value in properties do
		all[name] = value
	end
	return Build.make("Frame", all, children)
end

-- A dark see-through panel that grows around its children. Respects the player's own setting for how
-- see-through panels are.
function Build.panel(properties: Properties, radius: number, children: { Instance }?): Frame
	local all: Properties = {
		BackgroundColor3 = Theme.Panel,
		BackgroundTransparency = Theme.PanelTransparency * GuiService.PreferredTransparency,
		BorderSizePixel = 0,
	}
	for name, value in properties do
		all[name] = value
	end
	local panel = Build.group(all, children)
	Build.corner(radius).Parent = panel
	Build.edge().Parent = panel
	return panel
end

function Build.text(properties: Properties): TextLabel
	local all: Properties = {
		AutomaticSize = Enum.AutomaticSize.XY,
		BackgroundTransparency = 1,
		FontFace = Theme.Bold,
		Size = UDim2.new(),
		TextColor3 = Theme.Text,
	}
	for name, value in properties do
		all[name] = value
	end
	return Build.make("TextLabel", all)
end

-- A soft dark edge, for text that sits straight on the game view.
function Build.textShadow(): UIStroke
	return Build.make("UIStroke", { Color = Color3.new(), Transparency = 0.55, Thickness = 1.5 })
end

function Build.icon(
	source: Icons.Icon,
	size: number,
	color: Color3?,
	properties: Properties?
): ImageLabel
	local all: Properties = {
		BackgroundTransparency = 1,
		ImageColor3 = color or Color3.new(1, 1, 1),
		Size = UDim2.fromOffset(size, size),
	}
	for name, value in properties or {} do
		all[name] = value
	end
	local image = Build.make("ImageLabel", all) :: ImageLabel
	Icons.apply(image, source)
	return image
end

-- A bandana colour dot.
function Build.dot(size: number, color: Color3): Frame
	return Build.make("Frame", {
		Name = "Bandana",
		BackgroundColor3 = color,
		BorderSizePixel = 0,
		Size = UDim2.fromOffset(size, size),
	}, { Build.circle() })
end

-- A bar of ten small blocks.
function Build.blocks(color: Color3): (Meter, (Color3) -> ())
	local blocks: { Frame } = {}
	for index = 1, BLOCKS do
		blocks[index] = Build.make("Frame", {
			Name = "Block",
			BorderSizePixel = 0,
			LayoutOrder = index,
			Size = UDim2.fromOffset(8, 10),
		}, { Build.corner(2) })
	end
	local frame = Build.group({ Name = "Blocks" }, { Build.list(Enum.FillDirection.Horizontal, 3) })
	for _, block in blocks do
		block.Parent = frame
	end

	local lit = -1
	local function render()
		for index, block in blocks do
			local on = index <= lit
			block.BackgroundColor3 = if on then color else Theme.Empty
			block.BackgroundTransparency = if on then 0 else Theme.EmptyTransparency
		end
	end
	local function set(share: number)
		local count = math.clamp(math.ceil(share * BLOCKS - 0.001), 0, BLOCKS)
		if count ~= lit then
			lit = count
			render()
		end
	end
	set(0)
	return { frame = frame, set = set }, function(newColor: Color3)
		if newColor ~= color then
			color = newColor
			render()
		end
	end
end

-- One half of the hold circle: a clipped ring whose gradient hides what is not filled yet.
local function createHalf(right: boolean, thickness: number): (Frame, UIGradient)
	local gradient = Build.make("UIGradient", {
		Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0),
			NumberSequenceKeypoint.new(0.5, 0),
			NumberSequenceKeypoint.new(0.501, 1),
			NumberSequenceKeypoint.new(1, 1),
		}),
	})
	local stroke = Build.make("UIStroke", {
		ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
		BorderStrokePosition = Enum.BorderStrokePosition.Inner,
		Color = Theme.Accent,
		Thickness = thickness,
	}, { gradient })
	local ring = Build.make("Frame", {
		BackgroundTransparency = 1,
		Position = if right then UDim2.fromScale(-1, 0) else UDim2.new(),
		Size = UDim2.fromScale(2, 1),
	}, { Build.circle(), stroke })
	local half = Build.make("Frame", {
		Name = if right then "Right" else "Left",
		BackgroundTransparency = 1,
		ClipsDescendants = true,
		Position = UDim2.fromScale(if right then 0.5 else 0, 0),
		Size = UDim2.fromScale(0.5, 1),
	}, { ring })
	return half, gradient
end

-- A circle that fills clockwise from the top.
function Build.ring(size: number, thickness: number): Meter
	local right, rightGradient = createHalf(true, thickness)
	local left, leftGradient = createHalf(false, thickness)
	local track = Build.make("UIStroke", {
		ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
		BorderStrokePosition = Enum.BorderStrokePosition.Inner,
		Color = Theme.Line,
		Transparency = 0.75,
		Thickness = thickness,
	})
	local frame = Build.make("Frame", {
		Name = "HoldCircle",
		BackgroundTransparency = 1,
		Size = UDim2.fromOffset(size, size),
	}, { Build.circle(), track, right, left })

	local function set(share: number)
		local angle = math.clamp(share, 0, 1) * 360
		rightGradient.Rotation = math.min(angle, 180)
		leftGradient.Rotation = math.max(angle, 180)
		-- An empty half would still show a thin seam.
		right.Visible = angle > 0
		left.Visible = angle > 180
	end
	set(0)
	return { frame = frame, set = set }
end

return Build
