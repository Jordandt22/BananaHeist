--!strict
-- Puts a prop in someone's right hand.
local Held = {}

-- `grip` is the place on the prop's PrimaryPart that sits in the hand. With the arm stretched forward its
-- look direction points ahead and its up direction points up. False without a hand.
function Held.attach(prop: Model, grip: CFrame, character: Model): boolean
	local hand = character:FindFirstChild("RightHand")
	local socket = hand and hand:FindFirstChild("RightGripAttachment")
	local primary = prop.PrimaryPart
	if not (primary and hand and hand:IsA("BasePart") and socket and socket:IsA("Attachment")) then
		return false
	end
	for _, part in prop:GetDescendants() do
		if part:IsA("BasePart") then
			part.Anchored = false
			part.CanCollide = false
			part.CanQuery = false
			part.CanTouch = false
			part.Massless = true
		end
	end
	local weld = Instance.new("Weld")
	weld.Part0 = hand
	weld.Part1 = primary
	weld.C0 = socket.CFrame
	weld.C1 = grip
	weld.Parent = primary
	prop.Parent = character
	return true
end

return Held
