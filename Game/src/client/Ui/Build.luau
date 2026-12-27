--!strict
-- The pieces every screen is made of: panels, text, icons, block bars and the hold circle.
local GuiService = game:GetService("GuiService")
local UserInputService = game:GetService("UserInputService")

local Icons = require(script.Parent.Icons)
local Theme = require(script.Parent.Theme)

local BLOCKS: BlockStyle = { count = 10, size = Vector2.new(8, 10), gap = 3 }
local SPENT_SECONDS = 0.6

local Build = {
	KeySize = Vector2.new(25, 18),
}

export type Properties = { [string]: any }
export type Meter = { frame: Frame, set: (share: number) -> () }
export type BlockStyle = { count: number, size: Vector2, gap: number }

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

-- A coloured edge, for something that is selected or needs attention, or the thin light one again.
function Build.light(edge: UIStroke, color: Color3?)
	edge.Color = color or Theme.Line
	edge.Transparency = if color then 0 else Theme.LineTransparency
	edge.Thickness = if color then 2 else 1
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
-- see-through panels are. Pass an edge of your own to change it later.
function Build.panel(
	properties: Properties,
	radius: number,
	children: { Instance }?,
	edge: UIStroke?
): Frame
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
	local stroke = edge or Build.edge()
	stroke.Parent = panel
	return panel
end

-- An empty button that darkens under the mouse.
function Build.button(name: string, properties: Properties, radius: number): TextButton
	local all: Properties = {
		Name = name,
		BackgroundColor3 = Theme.Slot,
		BackgroundTransparency = Theme.SlotTransparency,
		BorderSizePixel = 0,
		Text = "",
	}
	for property, value in properties do
		all[property] = value
	end
	return Build.make("TextButton", all, { Build.corner(radius) })
end

-- TextSize is the height of a line, a mockup's font size is not: in Nunito the line is 1.36 as high.
function Build.fontSize(drawn: number): number
	return math.round(drawn * 1.36)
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

-- What a key is called on this player's keyboard.
function Build.getKeyName(key: Enum.KeyCode): string
	local name = UserInputService:GetStringForKeyCode(key)
	return if name ~= "" then name else key.Name
end

-- A key, or a picture of the button while you play with a controller. Returns a function that draws it,
-- yellow or dim.
function Build.key(key: Enum.KeyCode, button: Enum.KeyCode): (Frame, (lit: boolean) -> ())
	local text = Build.text({
		Name = "Text",
		AnchorPoint = Vector2.new(0.5, 0.5),
		FontFace = Theme.ExtraBold,
		Position = UDim2.fromScale(0.5, 0.5),
		TextSize = 13,
	})
	local image = Build.make("ImageLabel", {
		Name = "Button",
		AnchorPoint = Vector2.new(0.5, 0.5),
		BackgroundTransparency = 1,
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(20, 20),
	})
	local frame = Build.make("Frame", {
		Name = "Key",
		BorderSizePixel = 0,
		Size = UDim2.fromOffset(Build.KeySize.X, Build.KeySize.Y),
	}, { Build.corner(4), text, image })

	return frame,
		function(lit)
			local gamepad = UserInputService.PreferredInput == Enum.PreferredInput.Gamepad
			frame.BackgroundColor3 = if lit then Theme.Accent else Theme.Empty
			frame.BackgroundTransparency = if gamepad
				then 1
				elseif lit then 0
				else Theme.EmptyTransparency
			text.Visible = not gamepad
			text.Text = Build.getKeyName(key)
			text.TextColor3 = if lit then Theme.Panel else Theme.TextDim
			image.Visible = gamepad
			image.Image = UserInputService:GetImageForKeyCode(button)
			image.ImageTransparency = if lit then 0 else 0.5
		end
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

-- A bar of small blocks, ten unless told otherwise. Returns functions that change the colour, and that
-- outline for a moment the blocks that have just gone out below this share.
function Build.blocks(
	color: Color3,
	blockStyle: BlockStyle?
): (Meter, (color: Color3) -> (), (before: number) -> ())
	local style = blockStyle or BLOCKS
	local blocks: { Frame } = {}
	local outlines: { UIStroke } = {}
	for index = 1, style.count do
		outlines[index] = Build.make("UIStroke", {
			BorderStrokePosition = Enum.BorderStrokePosition.Inner,
			Color = Theme.Text,
			Enabled = false,
			Thickness = 1.5,
		})
		blocks[index] = Build.make("Frame", {
			Name = "Block",
			BorderSizePixel = 0,
			LayoutOrder = index,
			Size = UDim2.fromOffset(style.size.X, style.size.Y),
		}, { Build.corner(2), outlines[index] })
	end
	local frame = Build.group(
		{ Name = "Blocks" },
		{ Build.list(Enum.FillDirection.Horizontal, style.gap) }
	)
	for _, block in blocks do
		block.Parent = frame
	end

	local lit = -1
	local spentTo = 0
	local function render()
		for index, block in blocks do
			local on = index <= lit
			block.BackgroundColor3 = if on then color else Theme.Empty
			block.BackgroundTransparency = if on then 0 else Theme.EmptyTransparency
			outlines[index].Enabled = not on and index <= spentTo
		end
	end
	local function toCount(share: number): number
		return math.clamp(math.ceil(share * style.count - 0.001), 0, style.count)
	end
	local function set(share: number)
		local count = toCount(share)
		if count ~= lit then
			lit = count
			render()
		end
	end
	set(0)

	local function setColor(newColor: Color3)
		if newColor ~= color then
			color = newColor
			render()
		end
	end
	local clearing: thread? = nil
	local function showSpent(before: number)
		if clearing then
			task.cancel(clearing)
		end
		spentTo = toCount(before)
		render()
		clearing = task.delay(SPENT_SECONDS, function()
			clearing = nil
			spentTo = 0
			render()
		end)
	end
	return { frame = frame, set = set }, setColor, showSpent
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

-- A circle that fills clockwise from the top. `overView` is for one that sits straight on the game view:
-- what is not filled yet is dark, so it shows on a light floor too.
function Build.ring(size: number, thickness: number, overView: boolean?): Meter
	local right, rightGradient = createHalf(true, thickness)
	local left, leftGradient = createHalf(false, thickness)
	local track = Build.make("UIStroke", {
		ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
		BorderStrokePosition = Enum.BorderStrokePosition.Inner,
		Color = if overView then Theme.Panel else Theme.Line,
		Transparency = if overView then 0.45 else 0.75,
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
