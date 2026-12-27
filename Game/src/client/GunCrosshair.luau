--!strict
-- The crosshair: four bars and a dot, white with a dark edge. Yellow on a guard or the manager, grey
-- when something is in the way, faded while you cannot shoot. A ring around it fills during a reload.
-- The bazooka has its own (BazookaCrosshair), shown in its place. Neither shows while you are down.
local Players = game:GetService("Players")

local BazookaCrosshair = require(script.Parent.BazookaCrosshair)
local Ammo = require(script.Parent.Ui.Ammo)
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
local WAITING_FADE = 0.7
local RING_SIZE = 52
local RING_THICKNESS = 4

local GunCrosshair = {}
GunCrosshair.__index = GunCrosshair

type Mark = { frame: Frame, edge: UIStroke }
export type GunCrosshair = typeof(setmetatable(
	{} :: {
		gui: ScreenGui,
		gun: Frame,
		marks: { Mark },
		ring: Build.Meter,
		bazooka: BazookaCrosshair.BazookaCrosshair,
	},
	GunCrosshair
))

local function createMark(parent: Frame, x: number, y: number, width: number, height: number): Mark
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
		Parent = parent,
	}, { Build.corner(EDGE), edge })
	return { frame = frame, edge = edge }
end

local function isUp(): boolean
	return Players.LocalPlayer:GetAttribute("Down") ~= true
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
	local gun = Build.make("Frame", {
		Name = "Gun",
		BackgroundTransparency = 1,
		Size = UDim2.fromScale(1, 1),
		Parent = gui,
	})
	local marks = {
		createMark(gun, 0, 0, THICKNESS, THICKNESS),
		createMark(gun, 0, -DISTANCE, THICKNESS, LENGTH),
		createMark(gun, 0, DISTANCE, THICKNESS, LENGTH),
		createMark(gun, -DISTANCE, 0, LENGTH, THICKNESS),
		createMark(gun, DISTANCE, 0, LENGTH, THICKNESS),
	}
	local ring = Build.ring(RING_SIZE, RING_THICKNESS, true)
	ring.frame.Name = "ReloadRing"
	ring.frame.AnchorPoint = Vector2.new(0.5, 0.5)
	ring.frame.Position = UDim2.fromScale(0.5, 0.5)
	ring.frame.Visible = false
	ring.frame.Parent = gun
	gui.Parent = playerGui
	return setmetatable({
		gui = gui,
		gun = gun,
		marks = marks,
		ring = ring,
		bazooka = BazookaCrosshair.create(gui),
	}, GunCrosshair)
end

-- `waiting`: a shot would not go off now.
function GunCrosshair.show(
	self: GunCrosshair,
	onTarget: boolean,
	blocked: boolean,
	waiting: boolean
)
	local reload = Ammo.getReload()
	self.ring.frame.Visible = reload ~= nil
	self.ring.set(reload or 0)
	local faded = waiting and not reload -- the ring says it already
	local color = if onTarget then Theme.Accent elseif blocked then BLOCKED else OPEN
	for _, mark in self.marks do
		mark.frame.BackgroundColor3 = color
		mark.frame.BackgroundTransparency = if faded then WAITING_FADE else TRANSPARENCY
		mark.edge.Transparency = if faded then WAITING_FADE else EDGE_TRANSPARENCY
	end
	self.gun.Visible = true
	self.bazooka.hide()
	self.gui.Enabled = isUp()
end

-- `canBreak`: a breakable wall section or the counter is where you aim. `waiting`: no shot left, or not
-- yet.
function GunCrosshair.showBazooka(self: GunCrosshair, canBreak: boolean, waiting: boolean)
	self.gun.Visible = false
	self.bazooka.show(canBreak, waiting)
	self.gui.Enabled = isUp()
end

function GunCrosshair.hide(self: GunCrosshair)
	self.gui.Enabled = false
end

return GunCrosshair
