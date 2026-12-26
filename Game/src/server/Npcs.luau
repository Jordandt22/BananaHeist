--!strict
-- Small helpers shared by everyone the server walks around: guards and the manager.
local Players = game:GetService("Players")

local Npcs = {}

-- The parts of a route named 1, 2, 3..., in order.
function Npcs.readRoute(route: Instance): { BasePart }
	local parts: { BasePart } = {}
	for _, child in route:GetChildren() do
		if child:IsA("BasePart") and tonumber(child.Name) then
			table.insert(parts, child)
		end
	end
	table.sort(parts, function(a, b)
		return (tonumber(a.Name) :: number) < (tonumber(b.Name) :: number)
	end)
	return parts
end

-- A plain stand-in body, until there is a real model.
function Npcs.createDummy(skin: Color3, clothes: Color3): Model
	local look = Instance.new("HumanoidDescription")
	look.HeadColor = skin
	look.TorsoColor = clothes
	look.LeftArmColor = clothes
	look.RightArmColor = clothes
	look.LeftLegColor = clothes
	look.RightLegColor = clothes
	local dummy = Players:CreateHumanoidModelFromDescriptionAsync(look, Enum.HumanoidRigType.R15)
	dummy:SetAttribute("Placeholder", true)
	return dummy
end

-- Stands a model on a part, facing the way the part faces.
function Npcs.placeOn(model: Model, humanoid: Humanoid, root: BasePart, spot: BasePart)
	local height = Vector3.yAxis * (humanoid.HipHeight + root.Size.Y / 2)
	model:PivotTo(spot.CFrame.Rotation + spot.Position + height)
end

return Npcs
