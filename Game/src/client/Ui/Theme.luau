--!strict
-- The simple in-heist look, from the Figma variables "Simple HUD colours" (Vault/UI/UI Style and
-- Figma Mockups.md). The win panel keeps its own colours: it is the one themed screen.
local NUNITO = "rbxasset://fonts/families/Nunito.json"

return table.freeze({
	Panel = Color3.fromHex("#10141C"),
	PanelTransparency = 0.2,
	Slot = Color3.fromHex("#0B0E14"),
	SlotTransparency = 0.26,
	Line = Color3.new(1, 1, 1),
	LineTransparency = 0.88,
	Text = Color3.new(1, 1, 1),
	TextDim = Color3.fromHex("#B8C0CC"),
	Accent = Color3.fromHex("#FFD23F"),
	Danger = Color3.fromHex("#EF4B4B"),
	Empty = Color3.new(1, 1, 1),
	EmptyTransparency = 0.84,
	Health = Color3.fromHex("#EF4B4B"),
	Stamina = Color3.fromHex("#4DA6FF"),
	StaminaEmpty = Color3.fromHex("#B5D9FF"),
	DownTint = Color3.fromHex("#1C0707"),
	DownTintTransparency = 0.34,

	Bold = Font.new(NUNITO, Enum.FontWeight.Bold),
	ExtraBold = Font.new(NUNITO, Enum.FontWeight.ExtraBold),

	-- ScreenGui.DisplayOrder, back to front.
	Order = table.freeze({
		HitFlash = 2,
		Markers = 3,
		Tint = 5,
		Hud = 10,
		Lobby = 11, -- to 14
		Shop = 15,
		Down = 20,
		Win = 30,
	}),
})
