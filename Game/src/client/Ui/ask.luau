--!strict
-- Asks the server something through a remote. A menu and a room do not have the same remotes, so this
-- looks when it is needed and never waits.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

return function(name: string, ...: any)
	local remote = ReplicatedStorage:FindFirstChild(name)
	if remote and remote:IsA("RemoteEvent") then
		remote:FireServer(...)
	else
		warn(`There is no remote "{name}" on this server`)
	end
end
