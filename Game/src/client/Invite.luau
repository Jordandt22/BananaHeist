--!strict
-- Roblox's own window for inviting friends. Whoever accepts comes to this room, if there is one.
local Players = game:GetService("Players")
local SocialService = game:GetService("SocialService")
local Workspace = game:GetService("Workspace")

local Invite = {}

-- Yields. Whether this player may invite anyone; hide the button if not.
function Invite.isAllowed(): boolean
	local ok, allowed = pcall(function()
		return SocialService:CanSendGameInviteAsync(Players.LocalPlayer)
	end)
	return ok and allowed
end

function Invite.open()
	local options = Instance.new("ExperienceInviteOptions")
	local code = Workspace:GetAttribute("RoomCode")
	if type(code) == "string" then
		options.LaunchData = code
	end
	local ok, err = pcall(function()
		SocialService:PromptGameInvite(Players.LocalPlayer, options)
	end)
	if not ok then
		warn(`The invite window did not open: {err}`)
	end
end

return Invite
