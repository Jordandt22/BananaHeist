--!strict
-- A small panel with a pointer under it that follows a point in the world, such as a name over a
-- teammate. It is drawn on the screen, not as a BillboardGui: those do not draw in a playtest with
-- AlwaysOnTop. Its ScreenGui needs DeviceSafeInsets, because that is where the camera measures its
-- screen points from.
local Build = require(script.Parent.Build)
local Layout = require(script.Parent.Layout)
local Theme = require(script.Parent.Theme)

export type Tag = { frame: Frame, scale: UIScale }

local WorldTag = {}

local tags: { [Tag]: true } = {}
local currentScale = 1

function WorldTag.create(gui: ScreenGui, name: string, children: { Instance }): Tag
	local scale = Build.make("UIScale", { Scale = currentScale })
	local panel = Build.panel({
		Name = "Tag",
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 1, -7),
	}, 8, children)
	local pointer = Build.make("Frame", {
		Name = "Pointer",
		AnchorPoint = Vector2.new(0.5, 1),
		BackgroundTransparency = 1,
		ClipsDescendants = true,
		Position = UDim2.fromScale(0.5, 1),
		Size = UDim2.fromOffset(12, 7),
	}, {
		Build.make("TextLabel", {
			AnchorPoint = Vector2.new(0.5, 0.5),
			BackgroundTransparency = 1,
			Position = UDim2.fromScale(0.5, 0.4),
			Size = UDim2.fromOffset(16, 16),
			Text = "▼",
			TextColor3 = Theme.Panel,
			TextSize = 14,
			TextTransparency = Theme.PanelTransparency,
		}),
	})
	-- No size of its own: it is the point the tag points at.
	local frame = Build.make("Frame", {
		Name = name,
		BackgroundTransparency = 1,
		Size = UDim2.new(),
		Visible = false,
		Parent = gui,
	}, { panel, pointer, scale })
	local tag = { frame = frame, scale = scale }
	tags[tag] = true
	return tag
end

function WorldTag.destroy(tag: Tag)
	tags[tag] = nil
	tag.frame:Destroy()
end

-- Every frame. Without a point, or with one off the screen, the tag hides.
function WorldTag.follow(tag: Tag, camera: Camera, point: Vector3?)
	if point then
		local spot, onScreen = camera:WorldToViewportPoint(point)
		tag.frame.Position = UDim2.fromOffset(spot.X, spot.Y)
		tag.frame.Visible = onScreen
	else
		tag.frame.Visible = false
	end
end

function WorldTag.init()
	Layout.watch(function(metrics)
		currentScale = metrics.scale
		for tag in tags do
			tag.scale.Scale = currentScale
		end
	end)
end

return WorldTag
