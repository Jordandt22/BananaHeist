--!strict
-- The game's UI. Everything on screen comes from attributes the server sets (see Vault/Design/
-- Technical Architecture.md, "What the server publishes").
local StarterGui = game:GetService("StarterGui")

local ActionPrompts = require(script.ActionPrompts)
local Bars = require(script.Bars)
local Controls = require(script.Controls)
local CrewPanel = require(script.CrewPanel)
local DrillPanel = require(script.DrillPanel)
local GuardTags = require(script.GuardTags)
local KnockedDown = require(script.KnockedDown)
local Layout = require(script.Layout)
local Lobby = require(script.Lobby)
local Suspicion = require(script.Suspicion)
local TeammateMarkers = require(script.TeammateMarkers)
local Theme = require(script.Theme)
local Toolbar = require(script.Toolbar)
local TopBar = require(script.TopBar)
local WinPanel = require(script.WinPanel)
local WorldTag = require(script.WorldTag)

local SAFE = Enum.ScreenInsets.DeviceSafeInsets
local FULL = Enum.ScreenInsets.None

local Ui = {}

function Ui.init(actions: Controls.Actions)
	-- The crew panel takes its place, and it would cover the stars.
	StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.PlayerList, false)
	-- Our toolbar takes its place. The number key then needs its own binding (GunController).
	StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.Backpack, false)

	local tint = Layout.createGui("DownTint", Theme.Order.Tint, FULL)
	local hud = Layout.createGui("Hud", Theme.Order.Hud, SAFE)
	Layout.init(hud, tint)

	CrewPanel.mount(hud)
	local objective = TopBar.mount(hud)
	Controls.mount(hud, actions)
	if actions.aim and actions.shoot then
		Toolbar.mount(hud, actions.aim, actions.shoot, actions.peel)
	end
	if actions.ready then
		Lobby.mount(hud, objective, actions.ready)
	end
	ActionPrompts.mount(hud, Bars.mount(hud))
	DrillPanel.mount(hud)
	Suspicion.mount(hud)
	local markers = Layout.createGui("WorldTags", Theme.Order.Markers, SAFE)
	WorldTag.init()
	GuardTags.mount(markers)
	TeammateMarkers.mount(markers)
	KnockedDown.mount(Layout.createGui("KnockedDown", Theme.Order.Down, SAFE), tint)
	WinPanel.mount(
		Layout.createGui("Win", Theme.Order.Win + 1, SAFE),
		Layout.createGui("WinScrim", Theme.Order.Win, FULL)
	)
end

return Ui
