--!strict
-- A yellow arc around the middle of the screen, pointing at the guard who is noticing you. It fills as
-- they notice. Reads "Warning" and "WarningUserId" from models tagged "Guard".
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Build = require(script.Parent.Build)
local Icons = require(script.Parent.Icons)
local Layout = require(script.Parent.Layout)
local Theme = require(script.Parent.Theme)

local RADIUS = 62
local HALF_ANGLE = math.rad(30)
local STEPS = 8
local ARROW_RADIUS = 76
local MARK_RADIUS = 93

local Suspicion = {}

local function getPoint(radius: number, angle: number): UDim2
	return UDim2.fromOffset(math.cos(angle) * radius, math.sin(angle) * radius)
end

local function drawArc(path: Path2D, radius: number, from: number, to: number)
	local points = {}
	for step = 0, STEPS do
		local angle = from + (to - from) * step / STEPS
		table.insert(points, Path2DControlPoint.new(getPoint(radius, angle)))
	end
	path:SetControlPoints(points)
end

-- The guard closest to spotting you, and how close.
local function findNoticing(userId: number): (Vector3?, number)
	local position: Vector3?, most = nil, 0
	for _, guard in CollectionService:GetTagged("Guard") do
		local warning = guard:GetAttribute("Warning")
		if
			type(warning) == "number"
			and warning > most
			and guard:GetAttribute("WarningUserId") == userId
			and guard:IsA("Model")
		then
			position, most = guard:GetPivot().Position, warning
		end
	end
	return position, most
end

-- The direction on screen: up is where the camera looks.
local function getAngle(camera: Camera, position: Vector3): number
	local look = camera.CFrame.LookVector * Vector3.new(1, 0, 1)
	local ahead = if look.Magnitude > 0.01 then look.Unit else Vector3.zAxis
	local right = ahead:Cross(Vector3.yAxis)
	local away = position - camera.Focus.Position
	return math.atan2(-away:Dot(ahead), away:Dot(right))
end

function Suspicion.mount(gui: ScreenGui)
	local track = Build.make("Path2D", { Name = "Track", Color3 = Theme.Panel, ZIndex = 1 })
	Build.make("UIGradient", { Transparency = NumberSequence.new(0.2), Parent = track })
	local fill = Build.make("Path2D", { Name = "Fill", Color3 = Theme.Accent, ZIndex = 2 })
	local arrow = Build.icon(Icons.Arrow, 19, Theme.Accent, {
		Name = "Arrow",
		AnchorPoint = Vector2.new(0.5, 0.5),
	})
	local mark = Build.text({
		Name = "Mark",
		AnchorPoint = Vector2.new(0.5, 0.5),
		FontFace = Theme.ExtraBold,
		Text = "?",
		TextColor3 = Theme.Accent,
		TextSize = 18,
	})
	Build.textShadow().Parent = mark
	local frame = Build.make("Frame", {
		Name = "Suspicion",
		BackgroundTransparency = 1,
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.new(),
		Visible = false,
		Parent = gui,
	}, { track, fill, arrow, mark })

	local scale = 1
	Layout.watch(function(metrics)
		scale = metrics.scale
		track.Thickness = 8.7 * scale
		fill.Thickness = 4.4 * scale
		arrow.Size = UDim2.fromOffset(19 * scale, 19 * scale)
		mark.TextSize = 18 * scale
	end)

	local player = Players.LocalPlayer
	RunService.RenderStepped:Connect(function()
		local camera = Workspace.CurrentCamera
		local position, warning = findNoticing(player.UserId)
		local visible = position ~= nil
			and camera ~= nil
			and player:GetAttribute("Down") ~= true
			and Workspace:GetAttribute("HeistState") == "Playing"
		frame.Visible = visible
		if not (visible and position and camera) then
			return
		end
		local angle = getAngle(camera, position)
		local from, to = angle - HALF_ANGLE, angle + HALF_ANGLE
		drawArc(track, RADIUS * scale, from, to)
		drawArc(fill, RADIUS * scale, from, from + (to - from) * math.min(warning, 1))
		arrow.Position = getPoint(ARROW_RADIUS * scale, angle)
		arrow.Rotation = math.deg(angle)
		mark.Position = getPoint(MARK_RADIUS * scale, angle)
	end)
end

return Suspicion
