--!strict
-- The UI images. Made by Art/ui/build_sheets.py, which prints these rectangles. The simple
-- icons are stand-ins from the approved mockup; the items come from their 3D models.
local HUD_SHEET = 84854796826883
local SHOP_SHEET = 125335319565640
local LOBBY_SHEET = 116570992554165
local WIN_SHEET = 115860359704416
local PAPER_GRAIN = 123232733489842
local HIT_FLASH = 133949976434460

export type Icon = { sheet: number, offset: Vector2, size: Vector2 }

local function icon(sheet: number, x: number, y: number, width: number, height: number): Icon
	return table.freeze({
		sheet = sheet,
		offset = Vector2.new(x, y),
		size = Vector2.new(width, height),
	})
end

local Icons = {
	-- White, to be tinted.
	Bag = icon(HUD_SHEET, 8, 8, 112, 112),
	Card = icon(HUD_SHEET, 136, 8, 112, 112),
	Star = icon(HUD_SHEET, 264, 8, 112, 112),
	Bolt = icon(HUD_SHEET, 392, 8, 112, 112),
	Cool = icon(HUD_SHEET, 520, 8, 112, 112),
	Heart = icon(HUD_SHEET, 8, 392, 112, 112),
	HelpUp = icon(HUD_SHEET, 264, 392, 112, 112),
	Flame = icon(HUD_SHEET, 520, 392, 112, 112),
	Tick = icon(HUD_SHEET, 8, 136, 112, 112),
	Cross = icon(HUD_SHEET, 520, 136, 112, 112),
	Arrow = icon(HUD_SHEET, 136, 136, 112, 112),
	Aim = icon(HUD_SHEET, 8, 264, 112, 112),
	Jump = icon(HUD_SHEET, 136, 264, 112, 112),
	Crouch = icon(HUD_SHEET, 264, 264, 112, 112),
	Sprint = icon(HUD_SHEET, 392, 264, 112, 112),
	Reload = icon(HUD_SHEET, 8, 520, 112, 112),
	Roll = icon(HUD_SHEET, 136, 520, 112, 112),
	BananaBucks = icon(HUD_SHEET, 392, 520, 112, 112),
	-- In colour. Not for very small places: use Bag and Card there.
	Ammo = icon(HUD_SHEET, 136, 392, 112, 112),
	Drill = icon(HUD_SHEET, 392, 392, 112, 112),
	Gun = icon(HUD_SHEET, 264, 136, 112, 112),
	Peel = icon(HUD_SHEET, 392, 136, 112, 112),
	Keycard = icon(HUD_SHEET, 520, 520, 112, 112),
	LootBag = icon(HUD_SHEET, 520, 264, 112, 112),
	Bazooka = icon(SHOP_SHEET, 392, 264, 112, 112),
	BazookaSmall = icon(HUD_SHEET, 264, 520, 112, 112), -- yellow, for very small places

	-- The menu and the room, white.
	Play = icon(LOBBY_SHEET, 8, 8, 112, 112),
	Lock = icon(LOBBY_SHEET, 136, 8, 112, 112),
	Code = icon(LOBBY_SHEET, 264, 8, 112, 112),
	ShopBag = icon(LOBBY_SHEET, 392, 8, 112, 112),
	Copy = icon(LOBBY_SHEET, 8, 136, 112, 112),
	Invite = icon(LOBBY_SHEET, 136, 136, 112, 112),
	Crown = icon(LOBBY_SHEET, 264, 136, 112, 112),
	Leave = icon(LOBBY_SHEET, 392, 136, 112, 112),
	Bank = icon(LOBBY_SHEET, 8, 264, 112, 112),

	WinRosette = icon(WIN_SHEET, 4, 4, 600, 600),
	WinSeal = icon(WIN_SHEET, 616, 4, 192, 202),
	WinBananas = icon(WIN_SHEET, 820, 4, 168, 152),
	WinCoin = icon(WIN_SHEET, 820, 168, 100, 100),
	WinBag = icon(WIN_SHEET, 616, 220, 60, 60),
	WinStarOn = icon(WIN_SHEET, 684, 220, 64, 64),
	WinStarOff = icon(WIN_SHEET, 756, 220, 64, 64),
	WinTailLeft = icon(WIN_SHEET, 616, 300, 116, 144),
	WinTailRight = icon(WIN_SHEET, 744, 300, 116, 144),
	WinRivet = icon(WIN_SHEET, 872, 300, 24, 24),
	WinGuilloche = icon(WIN_SHEET, 4, 616, 780, 36),
}

-- What the shop sells, by the Id of an item, else of its slot (ShopConfig). In colour when it comes
-- from the 3D model, else white.
local SHOP: { [string]: Icon } = {
	Hat = icon(SHOP_SHEET, 8, 8, 112, 112),
	Fedora = icon(SHOP_SHEET, 264, 264, 112, 112),
	TopHat = icon(SHOP_SHEET, 136, 8, 112, 112),
	PropellerCap = icon(SHOP_SHEET, 264, 8, 112, 112),
	Eyes = icon(SHOP_SHEET, 392, 8, 112, 112),
	Sunglasses = icon(SHOP_SHEET, 8, 392, 112, 112),
	Face = icon(SHOP_SHEET, 8, 136, 112, 112),
	FakeMoustache = icon(SHOP_SHEET, 264, 392, 112, 112),
	Neck = icon(SHOP_SHEET, 136, 136, 112, 112),
	BowTie = icon(SHOP_SHEET, 8, 520, 112, 112),
	Feet = icon(SHOP_SHEET, 264, 136, 112, 112),
	Boots = icon(SHOP_SHEET, 136, 392, 112, 112),
	Sneakers = icon(SHOP_SHEET, 392, 392, 112, 112),
	GunSkin = icon(SHOP_SHEET, 392, 136, 112, 112),
	Gear = icon(SHOP_SHEET, 8, 264, 112, 112),
	GoldChain = icon(SHOP_SHEET, 136, 264, 112, 112),
	BananaBazooka = icon(SHOP_SHEET, 392, 264, 112, 112),
}

function Icons.getShop(slotId: string, itemId: string?): Icon
	return if itemId and SHOP[itemId] then SHOP[itemId] else SHOP[slotId] or Icons.Star
end

local function getContent(id: number): string
	return `rbxassetid://{id}`
end

Icons.PaperGrain = getContent(PAPER_GRAIN)
Icons.HitFlash = getContent(HIT_FLASH) -- white, to be tinted

function Icons.apply(image: ImageLabel, source: Icon)
	image.Image = getContent(source.sheet)
	image.ImageRectOffset = source.offset
	image.ImageRectSize = source.size
end

return table.freeze(Icons)
