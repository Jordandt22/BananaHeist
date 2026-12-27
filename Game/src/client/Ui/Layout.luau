--!strict
-- Where things go on any screen. Pieces are drawn at the size of the phone mockup (390 high) and grow
-- on taller screens: 1.15 at 720, as in the desktop mockup.
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")

local Build = require(script.Parent.Build)

local DESKTOP_HEIGHT = 720
local DESKTOP_SCALE = 1.15
local MAX_SCALE = 2.2
local EDGE = 16 -- to the edge of the screen; a notch counts towards it
-- The biggest thumb button (aim), from the bottom right corner to its own top left corner.
local THUMB = Vector2.new(78, 94)

export type Metrics = {
	size: Vector2, -- of the area free of notches
	scale: number,
	margin: number,
	topLeft: number, -- where Roblox's own top left buttons end
	topRight: number,
	topBar: number, -- height
	thumb: Vector2, -- top left corner of the aim button; the other touch buttons go around it
}

local Layout = {}

local safe: ScreenGui
local full: ScreenGui
local listeners: { (Metrics) -> () } = {}
local queued = false

function Layout.createGui(name: string, order: number, insets: Enum.ScreenInsets): ScreenGui
	return Build.make("ScreenGui", {
		Name = name,
		ClipToDeviceSafeArea = false, -- the shoot button's badge sticks out a little
		DisplayOrder = order,
		ResetOnSpawn = false,
		SafeAreaCompatibility = Enum.SafeAreaCompatibility.None,
		ScreenInsets = insets,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
		Parent = Players.LocalPlayer:WaitForChild("PlayerGui"),
	})
end

local function measure(): Metrics
	local size = safe.AbsoluteSize
	local topBar = GuiService.TopbarInset
	local notch = (full.AbsoluteSize.X - size.X) / 2
	local margin = math.max(EDGE - notch, 0)
	local scale = math.clamp(size.Y / DESKTOP_HEIGHT * DESKTOP_SCALE, 1, MAX_SCALE)
	return {
		size = size,
		scale = scale,
		margin = margin,
		topLeft = topBar.Min.X,
		topRight = if topBar.Width > 0
			then math.min(topBar.Max.X, size.X - margin)
			else size.X - margin,
		topBar = topBar.Max.Y,
		thumb = size - Vector2.xAxis * margin - THUMB * scale,
	}
end

-- Once per frame at most, however many things changed.
local function update()
	if queued then
		return
	end
	queued = true
	task.defer(function()
		queued = false
		if safe.AbsoluteSize.Y > 0 then
			local metrics = measure()
			for _, listener in listeners do
				listener(metrics)
			end
		end
	end)
end

-- Calls back now and whenever the screen or the top bar changes.
function Layout.watch(listener: (Metrics) -> ())
	table.insert(listeners, listener)
	update()
end

function Layout.init(safeGui: ScreenGui, fullGui: ScreenGui)
	safe, full = safeGui, fullGui
	safe:GetPropertyChangedSignal("AbsoluteSize"):Connect(update)
	full:GetPropertyChangedSignal("AbsoluteSize"):Connect(update)
	GuiService:GetPropertyChangedSignal("TopbarInset"):Connect(update)
end

return Layout
