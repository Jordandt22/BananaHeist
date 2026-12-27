--!strict
-- A button with words and an icon, for the lobby: yellow for what matters most, dark, or outlined.
local Build = require(script.Parent.Build)
local Icons = require(script.Parent.Icons)
local Theme = require(script.Parent.Theme)

export type Look = "Yellow" | "Dark" | "Outline"
export type LobbyButton = {
	button: TextButton,
	-- Changes the words, the look and the icon. Without a look it cannot be pressed.
	set: (words: string, look: Look?, icon: Icons.Icon?) -> (),
}

local SIDE = 16
local OFF_TRANSPARENCY = 0.5

local LobbyButton = {}

-- As wide as its words, unless `properties` has a width.
function LobbyButton.create(
	name: string,
	size: Vector2,
	textSize: number,
	properties: Build.Properties
): LobbyButton
	local edge = Build.edge()
	local icon = Build.icon(Icons.Tick, textSize + 3, nil, { Name = "Icon" })
	local label = Build.text({
		Name = "Words",
		FontFace = Theme.ExtraBold,
		LayoutOrder = 1,
		TextSize = Build.fontSize(textSize),
	})
	local isWide = size.X > 0
	local button = Build.button(name, {
		AutomaticSize = if isWide then Enum.AutomaticSize.None else Enum.AutomaticSize.X,
		Size = UDim2.fromOffset(size.X, size.Y),
	}, 10)
	for property, value in properties do
		if property ~= "Parent" then
			(button :: any)[property] = value
		end
	end
	local list = Build.list(Enum.FillDirection.Horizontal, 9)
	list.HorizontalAlignment = Enum.HorizontalAlignment.Center
	local children: { Instance } = { edge, list, icon, label }
	if not isWide then
		table.insert(children, Build.padding(SIDE, 0))
	end
	for _, child in children do
		child.Parent = button
	end
	button.Parent = properties.Parent

	local function set(words: string, look: Look?, newIcon: Icons.Icon?)
		local isYellow = look == "Yellow"
		local color = if isYellow then Theme.Panel else Theme.Text
		local faded = if look then 0 else OFF_TRANSPARENCY
		button.Active, button.AutoButtonColor = look ~= nil, look ~= nil
		button.BackgroundColor3 = if isYellow then Theme.Accent else Theme.Slot
		button.BackgroundTransparency = if look == "Outline" then Theme.SlotTransparency else 0
		edge.Thickness = if look == "Outline" then 2 else 1
		edge.Transparency = if isYellow then 1 elseif look == "Outline" then 0.7 else 0.8
		label.Text = words
		label.TextColor3, label.TextTransparency = color, faded
		icon.Visible = newIcon ~= nil
		icon.ImageColor3, icon.ImageTransparency = color, faded
		if newIcon then
			Icons.apply(icon, newIcon)
		end
	end
	return { button = button, set = set }
end

return LobbyButton
