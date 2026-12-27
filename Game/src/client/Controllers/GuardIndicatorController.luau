--!strict
-- The "?" that fills above a guard's head, and the "!" while it chases. In a search the "?" drains.
-- The same above a customer who sees a gun, with the "!" for the scream.
-- Placeholder look: UI Designer and UI Builder own the final one.
local CollectionService = game:GetService("CollectionService")

local TAGS = { "Guard", "Civilian" }
local EMPTY = Color3.fromRGB(70, 70, 70)
local FILL = Color3.fromRGB(255, 210, 40)
local ALERT = Color3.fromRGB(255, 60, 50)

local GuardIndicatorController = {}

-- Colours the bottom `amount` of the text.
local function fillSequence(amount: number): ColorSequence
	local edge = math.clamp(1 - amount, 0.001, 0.998)
	return ColorSequence.new({
		ColorSequenceKeypoint.new(0, EMPTY),
		ColorSequenceKeypoint.new(edge, EMPTY),
		ColorSequenceKeypoint.new(edge + 0.001, FILL),
		ColorSequenceKeypoint.new(1, FILL),
	})
end

local function addIndicator(person: Instance)
	local head = person:WaitForChild("Head", 10)
	if not head or not head:IsA("BasePart") then
		return
	end

	local billboard = Instance.new("BillboardGui")
	billboard.Name = "Indicator"
	billboard.Size = UDim2.fromScale(3, 3)
	billboard.StudsOffsetWorldSpace = Vector3.new(0, 2.5, 0)
	billboard.Enabled = false

	local label = Instance.new("TextLabel")
	label.BackgroundTransparency = 1
	label.Size = UDim2.fromScale(1, 1)
	label.Font = Enum.Font.FredokaOne
	label.TextScaled = true
	label.Parent = billboard

	local stroke = Instance.new("UIStroke")
	stroke.Thickness = 3
	stroke.Parent = label

	local gradient = Instance.new("UIGradient")
	gradient.Rotation = 90
	gradient.Parent = label

	local function render()
		local warning = person:GetAttribute("Warning")
		local amount = if type(warning) == "number" then warning else 0
		local alerted = person:GetAttribute("GuardState") == "Chase"
			or person:GetAttribute("Screaming") == true
		billboard.Enabled = alerted or amount > 0
		label.Text = if alerted then "!" else "?"
		label.TextColor3 = if alerted then ALERT else Color3.new(1, 1, 1)
		gradient.Enabled = not alerted
		gradient.Color = fillSequence(amount)
	end
	for _, attribute in { "Warning", "GuardState", "Screaming" } do
		person:GetAttributeChangedSignal(attribute):Connect(render)
	end
	render()

	billboard.Parent = head
end

function GuardIndicatorController.init()
	for _, tag in TAGS do
		CollectionService:GetInstanceAddedSignal(tag):Connect(addIndicator)
		for _, person in CollectionService:GetTagged(tag) do
			task.spawn(addIndicator, person)
		end
	end
end

return GuardIndicatorController
