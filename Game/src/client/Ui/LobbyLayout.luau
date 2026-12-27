--!strict
-- How the lobby's panels fit a screen, in the pixels of their mockups: WIDE (1280 x 720), and COMPACT
-- (844 x 390) where the wide one would get too small.
local Layout = require(script.Parent.Layout)

local SMALLEST_WIDE = 0.92 -- its smallest text is then still 12
local TOP_GAP, BOTTOM_GAP = 4, 8

export type Fit = {
	compact: boolean,
	size: Vector2, -- of the panel, before scaling
	scale: number,
	y: number, -- of its top edge, on the screen
}

local LobbyLayout = {}

-- `atTop`: the compact panel starts at the top of the screen, clear of the keyboard, not under Roblox's
-- own buttons.
function LobbyLayout.fit(
	metrics: Layout.Metrics,
	wide: Vector2,
	compact: Vector2,
	atTop: boolean?
): Fit
	local screen = metrics.size
	local wideScale =
		math.min(screen.X * 0.96 / wide.X, screen.Y * 0.94 / wide.Y, math.max(screen.Y / 720, 1))
	if wideScale >= SMALLEST_WIDE and screen.Y / 720 >= 0.75 then
		return {
			compact = false,
			size = wide,
			scale = wideScale,
			y = (screen.Y - wide.Y * wideScale) / 2,
		}
	end
	local most = math.min(screen.X / compact.X, screen.Y / 390, metrics.scale)
	local scale = math.max(most, 1)
	local top = if atTop then 12 else metrics.topBar + TOP_GAP
	local room = Vector2.new(screen.X - metrics.margin, screen.Y - top - BOTTOM_GAP)
	local size = compact:Min(room / scale)
	return {
		compact = true,
		size = size,
		scale = scale,
		y = if atTop then top else math.max(top, (screen.Y - size.Y * scale) / 2),
	}
end

return LobbyLayout
