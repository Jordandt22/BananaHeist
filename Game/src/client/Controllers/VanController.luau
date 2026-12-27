--!strict
-- Shows the getaway van driving off: doors shut, then away with everyone in it, seen from behind.
-- Only a picture on this screen; the server keeps the van parked and holds the riders still.
-- The van is a model tagged "VanModel" whose nose points along its look direction, with the optional
-- parts DoorLeft and DoorRight (placed open, pivot on the hinge, attribute "OpenAngle") and
-- WheelFrontLeft, WheelFrontRight, WheelRearLeft and WheelRearRight.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local VanConfig = require(ReplicatedStorage.Shared.Config.VanConfig)

local MODEL_TAG = "VanModel"
local DOOR_NAMES = { "DoorLeft", "DoorRight" }
local WHEEL_NAMES = { "WheelFrontLeft", "WheelFrontRight", "WheelRearLeft", "WheelRearRight" }

type Piece = { part: BasePart, offset: CFrame }
type Trip = {
	van: Model,
	leftAt: number,
	parked: CFrame,
	doors: { Piece },
	wheels: { Piece },
	riders: { Piece }?, -- once the doors are shut, so everyone is standing where the server holds them
	cameraFrom: CFrame,
}

local VanController = {}

local trip: Trip? = nil

local function getPieces(van: Model, parked: CFrame, names: { string }): { Piece }
	local pieces: { Piece } = {}
	for _, name in names do
		local part = van:FindFirstChild(name)
		if part and part:IsA("BasePart") then
			table.insert(pieces, { part = part, offset = parked:ToObjectSpace(part:GetPivot()) })
		end
	end
	return pieces
end

local function getRiders(parked: CFrame): { Piece }
	local riders: { Piece } = {}
	for _, player in Players:GetPlayers() do
		local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
		if player:GetAttribute("InVan") and root and root:IsA("BasePart") then
			table.insert(riders, { part = root, offset = parked:ToObjectSpace(root.CFrame) })
		end
	end
	return riders
end

-- The van and its doors and wheels, this far along: doorShare 0 is open and 1 is shut.
local function pose(current: Trip, distance: number, doorShare: number): CFrame
	local pivot = current.parked * CFrame.new(0, 0, -distance)
	current.van:PivotTo(pivot)
	for _, door in current.doors do
		local openAngle = door.part:GetAttribute("OpenAngle")
		local degrees = if type(openAngle) == "number" then openAngle else 0
		door.part:PivotTo(pivot * door.offset * CFrame.Angles(0, math.rad(-degrees * doorShare), 0))
	end
	local turn = CFrame.Angles(-distance / VanConfig.WheelRadius, 0, 0)
	for _, wheel in current.wheels do
		local offset = wheel.offset
		wheel.part:PivotTo(pivot * CFrame.new(offset.Position) * turn * offset.Rotation)
	end
	return pivot
end

local function step()
	local current = trip
	if not current then
		return
	end
	local seconds = math.max(Workspace:GetServerTimeNow() - current.leftAt, 0)
	local doorShare = math.clamp(seconds / VanConfig.DoorSeconds, 0, 1)
	local driving = math.max(seconds - VanConfig.DoorSeconds, 0)
	local distance = math.min(VanConfig.Acceleration * driving ^ 2 / 2, VanConfig.MaxDistance)
	local pivot = pose(current, distance, doorShare)

	if doorShare == 1 then
		local riders = current.riders or getRiders(current.parked)
		current.riders = riders
		for _, rider in riders do
			rider.part.CFrame = pivot * rider.offset
		end
	end

	local camera = Workspace.CurrentCamera
	if camera then
		local target = pivot.Position + Vector3.yAxis * VanConfig.CameraHeight
		local view = CFrame.lookAt(current.parked * VanConfig.CameraOffset, target)
		local eased =
			TweenService:GetValue(doorShare, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
		camera.CameraType = Enum.CameraType.Scriptable
		camera.CFrame = current.cameraFrom:Lerp(view, eased)
	end
end

-- The new character may have come while the camera was on the van; then nothing has pointed it there.
local function giveCameraBack()
	local camera = Workspace.CurrentCamera
	if not camera then
		return
	end
	local character = Players.LocalPlayer.Character
	camera.CameraSubject = (character and character:FindFirstChildOfClass("Humanoid"))
		or camera.CameraSubject
	camera.CameraType = Enum.CameraType.Custom
end

local function update()
	local before = trip
	if before then
		trip = nil
		pose(before, 0, 0)
		giveCameraBack()
	end
	local leftAt = Workspace:GetAttribute("LeftAt")
	local van = CollectionService:GetTagged(MODEL_TAG)[1]
	if type(leftAt) == "number" and van and van:IsA("Model") and Workspace.CurrentCamera then
		local parked = van:GetPivot()
		trip = {
			van = van,
			leftAt = leftAt,
			parked = parked,
			doors = getPieces(van, parked, DOOR_NAMES),
			wheels = getPieces(van, parked, WHEEL_NAMES),
			riders = nil,
			cameraFrom = Workspace.CurrentCamera.CFrame,
		}
	end
end

function VanController.init()
	Workspace:GetAttributeChangedSignal("LeftAt"):Connect(update)
	RunService:BindToRenderStep("VanDrive", Enum.RenderPriority.Camera.Value + 1, step)
	update()
end

return VanController
