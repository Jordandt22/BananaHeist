--!strict
-- The bazooka's crosshair: a ring, four lines and a dot, white with a dark edge. Larger, with the lines
-- reaching into the ring, on something it can break.
-- Sizes are whole pixels but strokes are not, so every line is a thin core with a stroke around it.
local Build = require(script.Parent.Ui.Build)

local CORE = 2
local WAITING_FADE = 0.7

type Style = {
	ring: number, -- across, to the middle of its line
	thickness: number,
	line: { start: number, length: number }, -- of the core, from the middle of the screen
	dot: number,
	edge: number, -- how far the dark edge sticks out
	edgeTransparency: number,
}

local NORMAL: Style = {
	ring = 26,
	thickness = 2.4,
	line = { start = 15, length = 8 },
	dot = 3.6,
	edge = 1.2,
	edgeTransparency = 0.5,
}
local BREAKABLE: Style = {
	ring = 30,
	thickness = 3.4,
	line = { start = 9, length = 19 },
	dot = 5.2,
	edge = 1.2,
	edgeTransparency = 0.28,
}
local SIDES = {
	Vector2.new(0, -1),
	Vector2.new(0, 1),
	Vector2.new(-1, 0),
	Vector2.new(1, 0),
}

export type BazookaCrosshair = {
	show: (canBreak: boolean, waiting: boolean) -> (),
	hide: () -> (),
}

local BazookaCrosshair = {}

local function createStroke(color: Color3, thickness: number, transparency: number): UIStroke
	return Build.make("UIStroke", {
		ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
		BorderStrokePosition = Enum.BorderStrokePosition.Outer,
		Color = color,
		Thickness = thickness,
		Transparency = transparency,
	})
end

-- One layer of the picture, `extra` thicker on every side than the white one.
local function createLayer(
	style: Style,
	color: Color3,
	extra: number,
	transparency: number,
	zIndex: number
): { Frame }
	local ringStroke = createStroke(color, style.thickness + 2 * extra, transparency)
	ringStroke.BorderStrokePosition = Enum.BorderStrokePosition.Center
	local pieces: { Frame } = {
		Build.make("Frame", {
			Name = "Ring",
			AnchorPoint = Vector2.new(0.5, 0.5),
			BackgroundTransparency = 1,
			Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.fromOffset(style.ring, style.ring),
			ZIndex = zIndex,
		}, { Build.circle(), ringStroke }),
	}
	local function addBar(name: string, side: Vector2, start: number, size: Vector2, across: number)
		table.insert(
			pieces,
			Build.make("Frame", {
				Name = name,
				AnchorPoint = Vector2.new(0.5, 0.5) - side / 2,
				BackgroundColor3 = color,
				BackgroundTransparency = transparency,
				BorderSizePixel = 0,
				Position = UDim2.new(0.5, side.X * start, 0.5, side.Y * start),
				Size = UDim2.fromOffset(size.X, size.Y),
				ZIndex = zIndex,
			}, {
				Build.corner(CORE / 2),
				createStroke(color, (across - CORE) / 2 + extra, transparency),
			})
		)
	end
	for _, side in SIDES do
		local size = if side.X == 0
			then Vector2.new(CORE, style.line.length)
			else Vector2.new(style.line.length, CORE)
		addBar("Line", side, style.line.start, size, style.thickness)
	end
	addBar("Dot", Vector2.zero, 0, Vector2.new(CORE, CORE), style.dot)
	return pieces
end

type Picture = { frame: Frame, fade: (faded: boolean) -> () }

local function createPicture(name: string, style: Style, parent: Instance): Picture
	local dark = createLayer(style, Color3.new(0, 0, 0), style.edge, style.edgeTransparency, 1)
	local white = createLayer(style, Color3.new(1, 1, 1), 0, 0, 2)
	local frame = Build.make("Frame", {
		Name = name,
		BackgroundTransparency = 1,
		Size = UDim2.fromScale(1, 1),
		Visible = false,
		Parent = parent,
	})
	for _, layer in { dark, white } do
		for _, piece in layer do
			piece.Parent = frame
		end
	end

	local function setLayer(layer: { Frame }, transparency: number)
		for _, piece in layer do
			if piece.Name ~= "Ring" then -- the ring is only a stroke
				piece.BackgroundTransparency = transparency
			end
			local stroke = piece:FindFirstChildOfClass("UIStroke")
			if stroke then
				stroke.Transparency = transparency
			end
		end
	end
	local isFaded = false
	return {
		frame = frame,
		fade = function(faded)
			if faded ~= isFaded then
				isFaded = faded
				setLayer(dark, if faded then WAITING_FADE else style.edgeTransparency)
				setLayer(white, if faded then WAITING_FADE else 0)
			end
		end,
	}
end

function BazookaCrosshair.create(parent: Instance): BazookaCrosshair
	local normal = createPicture("Bazooka", NORMAL, parent)
	local breakable = createPicture("BazookaOnBreakable", BREAKABLE, parent)
	return {
		show = function(canBreak, waiting)
			-- Without a shot there is nothing it can break.
			local large = canBreak and not waiting
			normal.frame.Visible, breakable.frame.Visible = not large, large
			normal.fade(waiting)
		end,
		hide = function()
			normal.frame.Visible, breakable.frame.Visible = false, false
		end,
	}
end

return BazookaCrosshair
