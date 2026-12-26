--!strict
-- The crosshair: four bars and a dot, white with a dark edge. Yellow on a guard or the manager, grey
-- when something is in the way, faded while reloading.
local Build = require(script.Parent.Ui.Build)
local Theme = require(script.Parent.Ui.Theme)

local OPEN = Color3.new(1, 1, 1)
local BLOCKED = Color3.fromRGB(150, 150, 150)
-- Offsets are whole pixels, so these are rounded from the drawing (2.6, 9.1 and 11.05).
local THICKNESS = 3
local LENGTH = 9
local DISTANCE = 11 -- from the middle of the screen to the middle of a bar
local EDGE = 1.3
local TRANSPARENCY = 0.05
local EDGE_TRANSPARENCY = 0.45
local RELOADING_FADE = 0.7

local GunCrosshair = {}
GunCrosshair.__index = GunCrosshair

type Mark = { frame: Frame, edge: UIStroke }
export type GunCrosshair = typeof(setmetatable(
	{} :: { gui: ScreenGui, marks: { Mark } },
	GunCrosshair
))

local function createMark(gui: ScreenGui, x: number, y: number, width: number, height: number): Mark
	local edge = Build.make("UIStroke", {
		ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
		BorderStrokePosition = Enum.BorderStrokePosition.Outer,
		Color = Color3.new(0, 0, 0),
		Thickness = EDGE,
	})
	local frame = Build.make("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		BorderSizePixel = 0,
		Position = UDim2.new(0.5, x, 0.5, y),
		Size = UDim2.fromOffset(width, height),
		Parent = gui,
	}, { Build.corner(EDGE), edge })
	return { frame = frame, edge = edge }
end

function GunCrosshair.new(playerGui: PlayerGui): GunCrosshair
	local gui = Build.make("ScreenGui", {
		Name = "GunCrosshair",
		DisplayOrder = Theme.Order.Hud,
		Enabled = false,
		ResetOnSpawn = false,
		SafeAreaCompatibility = Enum.SafeAreaCompatibility.None,
		ScreenInsets = Enum.ScreenInsets.None, -- the camera's middle is the middle of the whole screen
	})
	local marks = {
		createMark(gui, 0, 0, THICKNESS, THICKNESS),
		createMark(gui, 0, -DISTANCE, THICKNESS, LENGTH),
		createMark(gui, 0, DISTANCE, THICKNESS, LENGTH),
		createMark(gui, -DISTANCE, 0, LENGTH, THICKNESS),
		createMark(gui, DISTANCE, 0, LENGTH, THICKNESS),
	}
	gui.Parent = playerGui
	return setmetatable({ gui = gui, marks = marks }, GunCrosshair)
end

function GunCrosshair.show(
	self: GunCrosshair,
	onTarget: boolean,
	blocked: boolean,
	reloading: boolean
)
	local color = if onTarget then Theme.Accent elseif blocked then BLOCKED else OPEN
	for _, mark in self.marks do
		mark.frame.BackgroundColor3 = color
		mark.frame.BackgroundTransparency = if reloading then RELOADING_FADE else TRANSPARENCY
		mark.edge.Transparency = if reloading then RELOADING_FADE else EDGE_TRANSPARENCY
	end
	self.gui.Enabled = true
end

function GunCrosshair.hide(self: GunCrosshair)
	self.gui.Enabled = false
end

return GunCrosshair
