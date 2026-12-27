--!strict
-- Shows the menu, the room or the heist's own UI, one at a time.
local GuiService = game:GetService("GuiService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local LobbyCamera = require(script.Parent.Parent.Controllers.LobbyCamera)
local Build = require(script.Parent.Build)
local JoinPanel = require(script.Parent.JoinPanel)
local Layout = require(script.Parent.Layout)
local LobbyHome = require(script.Parent.LobbyHome)
local LobbyRoom = require(script.Parent.LobbyRoom)
local Phase = require(script.Parent.Phase)
local Shop = require(script.Parent.Shop)
local Theme = require(script.Parent.Theme)

local SAFE = Enum.ScreenInsets.DeviceSafeInsets
local FULL = Enum.ScreenInsets.None
-- How dark the street is behind the menu and behind the room.
local HOME_SHADE, ROOM_SHADE = 0.6, 0.42

local LobbyScreens = {}

function LobbyScreens.mount(hud: ScreenGui, shop: Shop.Shop)
	local order = Theme.Order.Lobby
	local shadeGui = Layout.createGui("LobbyShade", order, FULL)
	local shade = Build.make("Frame", {
		Name = "Shade",
		BackgroundColor3 = Theme.Panel,
		BorderSizePixel = 0,
		Size = UDim2.fromScale(1, 1),
		Parent = shadeGui,
	})

	local home: LobbyHome.Home
	local room: LobbyRoom.Room
	-- A controller needs something to start from.
	local function selectFirst()
		if UserInputService.PreferredInput == Enum.PreferredInput.Gamepad then
			local screen: any = if Phase.isMenu()
				then home
				elseif Phase.isInRoom() then room
				else nil
			GuiService.SelectedObject = if screen then screen.getFirst() else nil
		end
	end
	local isShopOpen = false
	local show: () -> ()
	local function openShop()
		isShopOpen = true
		shop.open(function()
			isShopOpen = false
			show()
		end)
		-- They would shine through.
		home.setOn(false)
		room.setOn(false)
	end
	local join = JoinPanel.mount(
		Layout.createGui("Join", order + 3, SAFE),
		Layout.createGui("JoinScrim", order + 2, FULL),
		function(isOpen)
			home.setProblemOn(not isOpen)
			if not isOpen then
				selectFirst()
			end
		end
	)
	home = LobbyHome.mount(
		Layout.createGui("Home", order + 1, SAFE),
		{ join = join.open, shop = openShop }
	)
	room = LobbyRoom.mount(Layout.createGui("Room", order + 1, SAFE), openShop)

	function show()
		local isMenu, isInRoom = Phase.isMenu(), Phase.isInRoom()
		local isLobby = isMenu or isInRoom
		if not isMenu then
			join.close()
		end
		home.setOn(isMenu and not isShopOpen)
		room.setOn(isInRoom and not isShopOpen)
		hud.Enabled = not isLobby
		shadeGui.Enabled = isLobby
		shade.BackgroundTransparency = if isMenu then HOME_SHADE else ROOM_SHADE
		GuiService.TouchControlsEnabled = not isLobby -- the thumbstick
		LobbyCamera.setOn(isLobby)
		if not isShopOpen then
			selectFirst()
		end
	end
	Workspace:GetAttributeChangedSignal("HeistState"):Connect(show)
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(selectFirst)
	show()
	-- At the start the screens are drawn only once the size of the screen is known, and a button can be
	-- selected a frame after that.
	Layout.watch(function()
		task.delay(0, function()
			if not GuiService.SelectedObject then
				selectFirst()
			end
		end)
	end)
end

return LobbyScreens
