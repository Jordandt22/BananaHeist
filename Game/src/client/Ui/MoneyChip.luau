--!strict
-- A small panel with your Banana Bucks (the player attribute "Money"). Without an amount while it is
-- loading and when nothing is saved for you.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Money = require(ReplicatedStorage.Shared.Money)
local Build = require(script.Parent.Build)
local Icons = require(script.Parent.Icons)
local Theme = require(script.Parent.Theme)

local MoneyChip = {}

-- `scale` makes it bigger with the screen, for one that is not inside a panel.
function MoneyChip.create(
	height: number,
	textSize: number,
	properties: Build.Properties,
	scale: number?
): Frame
	local amount = Build.text({
		Name = "Amount",
		FontFace = Theme.ExtraBold,
		LayoutOrder = 1,
		TextSize = Build.fontSize(textSize),
	})
	local all: Build.Properties = {
		Name = "BananaBucks",
		AutomaticSize = Enum.AutomaticSize.X,
		BackgroundColor3 = Theme.Slot,
		Size = UDim2.fromOffset(0, height),
	}
	for name, value in properties do
		all[name] = value
	end
	local chip = Build.panel(all, 9, {
		Build.padding(13, 0),
		Build.make("UIScale", { Scale = scale or 1 }),
		Build.list(Enum.FillDirection.Horizontal, 7),
		Build.icon(Icons.BananaBucks, textSize + 4),
		amount,
	})

	local player = Players.LocalPlayer
	local function render()
		local money = player:GetAttribute("Money")
		amount.Text = if type(money) == "number" then Money.format(money) else "-"
	end
	local connection = player:GetAttributeChangedSignal("Money"):Connect(render)
	chip.Destroying:Once(function()
		connection:Disconnect()
	end)
	render()
	return chip
end

return MoneyChip
