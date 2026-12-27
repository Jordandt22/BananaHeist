--!strict
-- The list of rooms that all servers share. Entries vanish by themselves when a room stops renewing them.
-- Every function yields, and gives an error when the list cannot be reached.
local MemoryStoreService = game:GetService("MemoryStoreService")

local RoomRules = require(script.Parent.RoomRules)

local NEW_SECONDS = 120 -- until the new room's server has to be there
local ARRIVING_SECONDS = 45 -- an open room is listed this long before its first player is there
local LISTED_SECONDS = 90
local OPEN_ROOMS_READ = 20

local RoomDirectory = {
	RenewSeconds = 30, -- well below LISTED_SECONDS
	RetrySeconds = 5, -- when renewing failed
}

local function getRooms(): MemoryStoreHashMap
	return MemoryStoreService:GetHashMap("Rooms") -- by code
end

local function getOpenRooms(): MemoryStoreSortedMap
	return MemoryStoreService:GetSortedMap("OpenRooms") -- with a place left, the fullest first
end

-- For a new room, before anyone is there. False when the code is taken.
function RoomDirectory.add(code: string, room: RoomRules.Room): boolean
	local added = false
	getRooms():UpdateAsync(code, function(old: any): any
		added = old == nil
		return if added then room else nil
	end, NEW_SECONDS)
	if added and room.Open then
		getOpenRooms():SetAsync(code, room, ARRIVING_SECONDS, -room.Count)
	end
	return added
end

function RoomDirectory.find(code: string): RoomRules.Room?
	local room = getRooms():GetAsync(code)
	return if RoomRules.isRoom(room) then room else nil
end

-- `isListed`: whether Play may send players there now.
function RoomDirectory.renew(code: string, room: RoomRules.Room, isListed: boolean)
	if isListed then
		getOpenRooms():SetAsync(code, room, LISTED_SECONDS, -room.Count)
	elseif room.Open then
		getOpenRooms():RemoveAsync(code)
	end
	getRooms():SetAsync(code, room, LISTED_SECONDS)
end

function RoomDirectory.remove(code: string, room: RoomRules.Room)
	if room.Open then
		getOpenRooms():RemoveAsync(code)
	end
	getRooms():RemoveAsync(code)
end

function RoomDirectory.listOpen(): { RoomRules.Listing }
	local listings: { RoomRules.Listing } = {}
	local items = getOpenRooms():GetRangeAsync(Enum.SortDirection.Ascending, OPEN_ROOMS_READ)
	for _, item in items do
		if RoomRules.isRoom(item.value) then
			table.insert(listings, { code = item.key, room = item.value })
		end
	end
	return listings
end

return RoomDirectory
