--!strict
-- The sizes and places of the shop's pieces, and how the panel fits a screen. Two styles, both in the
-- pixels of their mockup: WIDE (1280 x 720), and COMPACT (844 x 390) where the wide one does not fit.
local Layout = require(script.Parent.Layout)

local CARDS_IN_ROW = 3
local CHIP_GAP = 10 -- on both sides of the money
local CHIP_ROOM = 137 -- for $1,000,000 on a narrow phone

-- Places are from the top left corner of the panel; `Bottom` ones from its bottom edge.
export type Style = {
	compact: boolean,
	padding: number,
	title: { y: number, size: number },
	chip: { height: number, text: number },
	close: number, -- its size
	header: number, -- the middle of the title, the chip and the close button
	tabs: { x: number, y: number, height: number, width: number?, gap: number },
	line: number, -- the words above the cards
	cards: { y: number, size: Vector2, gap: number, picture: number, icon: number },
	cardText: { inset: number, name: number, price: number },
	preview: { y: number, width: number },
	previewBottom: number,
	words: { width: number, gap: number }, -- beside the preview, or under it without a gap
	nameBottom: number,
	slotBottom: number,
	leftBottom: number,
	button: { bottom: number, height: number, text: number },
	name: number, -- text size
	small: number, -- text size
}

local WIDE_SIZE = Vector2.new(940, 556)
local WIDE: Style = {
	compact = false,
	padding = 22,
	title = { y = 41, size = 26 },
	chip = { height = 38, text = 16 },
	close = 38,
	header = 41,
	tabs = { x = 22, y = 77, height = 40, gap = 8 },
	line = 141,
	cards = { y = 163, size = Vector2.new(170, 179), gap = 12, picture = 118, icon = 64 },
	cardText = { inset = 12, name = 15, price = 14 },
	preview = { y = 133, width = 300 },
	previewBottom = 187,
	words = { width = 300, gap = 0 },
	nameBottom = 162,
	slotBottom = 135,
	leftBottom = 101,
	button = { bottom = 32, height = 48, text = 18 },
	name = 20,
	small = 13,
}
-- Tabs and close button are 44 high, not 40 as drawn: easier to hit with a thumb.
local COMPACT_SIZE = Vector2.new(750, 366)
local COMPACT: Style = {
	compact = true,
	padding = 12,
	title = { y = 32, size = 18 },
	chip = { height = 40, text = 14 },
	close = 44,
	header = 32,
	tabs = { x = 133, y = 10, height = 44, width = 46, gap = 8 },
	line = 70,
	cards = { y = 86, size = Vector2.new(120, 144), gap = 8, picture = 84, icon = 48 },
	cardText = { inset = 9, name = 13, price = 12 },
	preview = { y = 63, width = 150 },
	previewBottom = 14,
	words = { width = 170, gap = 10 },
	nameBottom = 133,
	slotBottom = 110,
	leftBottom = 80,
	button = { bottom = 12, height = 48, text = 16 },
	name = 16,
	small = 12,
}
local COLUMN_GAP = 16 -- between the cards and the preview
local TOP_GAP = 4 -- under Roblox's own buttons, on a phone
local BOTTOM_GAP = 8

export type Fit = {
	style: Style,
	size: Vector2, -- of the panel, before scaling
	scale: number,
	y: number, -- of its top edge, on the screen
	cardsWidth: number, -- of the whole list
	cardWidth: number,
	previewX: number,
	previewWidth: number,
	wordsX: number,
	tabsX: number,
}

local ShopLayout = {
	CardsInRow = CARDS_IN_ROW,
	ChipGap = CHIP_GAP,
}

function ShopLayout.fit(metrics: Layout.Metrics, tabCount: number): Fit
	local screen = metrics.size
	local style, size, scale = WIDE, WIDE_SIZE, 1
	local wideScale = math.min(
		screen.X * 0.96 / WIDE_SIZE.X,
		screen.Y * 0.94 / WIDE_SIZE.Y,
		math.max(screen.Y / 720, 1)
	)
	local top = 0
	if wideScale >= 1 then
		scale = wideScale
	else
		style = COMPACT
		local most = math.min(screen.X / COMPACT_SIZE.X, screen.Y / 390, metrics.scale)
		scale = math.max(most, 1)
		top = metrics.topBar + TOP_GAP
		local room = Vector2.new(screen.X - metrics.margin, screen.Y - top - BOTTOM_GAP)
		size = COMPACT_SIZE:Min(room / scale)
	end

	-- On a narrow phone the preview and the cards give way, not the buttons.
	local narrower = (if style.compact then COMPACT_SIZE.X else WIDE_SIZE.X) - size.X
	local previewWidth = style.preview.width - math.floor(narrower / 2)
	local besideWidth = if style.words.gap > 0 then style.words.gap + style.words.width else 0
	local previewX = size.X - style.padding - previewWidth - besideWidth
	local cardsWidth = previewX - COLUMN_GAP - style.padding
	-- The tabs move towards the title where they would touch the money.
	local tabsX = style.tabs.x
	if style.tabs.width then
		local tabsWidth = tabCount * (style.tabs.width + style.tabs.gap) - style.tabs.gap
		local chipX = size.X - style.padding - style.close - CHIP_GAP - CHIP_ROOM
		tabsX = math.min(tabsX, chipX - CHIP_GAP - tabsWidth)
	end
	local gaps = (CARDS_IN_ROW - 1) * style.cards.gap
	return {
		style = style,
		size = size,
		scale = scale,
		y = math.max(top, (screen.Y - size.Y * scale) / 2),
		cardsWidth = cardsWidth,
		cardWidth = math.min(style.cards.size.X, math.floor((cardsWidth - gaps) / CARDS_IN_ROW)),
		previewX = previewX,
		previewWidth = previewWidth,
		wordsX = size.X - style.padding - style.words.width,
		tabsX = tabsX,
	}
end

return ShopLayout
