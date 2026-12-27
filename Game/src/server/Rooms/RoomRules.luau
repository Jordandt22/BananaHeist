--!strict
-- Codes, and which room to join. Pure rules, checked by tests/RoomRules.spec.luau.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local RoomConfig = require(ReplicatedStorage.Shared.Config.RoomConfig)

export type Room = {
	Id: string, -- of its reserved server
	Open: boolean, -- anyone may be sent there by Play
	Count: number, -- players in it
}
export type Listing = { code: string, room: Room }

local RoomRules = {}

function RoomRules.createCode(random: Random): string
	local letters = RoomConfig.CodeLetters
	local code = table.create(RoomConfig.CodeLength)
	for index = 1, RoomConfig.CodeLength do
		local pick = random:NextInteger(1, #letters)
		code[index] = letters:sub(pick, pick)
	end
	return table.concat(code)
end

-- What a player typed as a code, or nil when it cannot be one. Small letters, spaces and dashes are fine.
function RoomRules.cleanCode(typed: unknown): string?
	if type(typed) ~= "string" or #typed > 4 * RoomConfig.CodeLength then
		return nil
	end
	local code = typed:upper():gsub("[%s%-]", "")
	if #code ~= RoomConfig.CodeLength or code:find(`[^{RoomConfig.CodeLetters}]`) then
		return nil
	end
	return code
end

-- Whether something from the directory is a room.
function RoomRules.isRoom(value: any): boolean
	return type(value) == "table"
		and type(value.Id) == "string"
		and type(value.Open) == "boolean"
		and type(value.Count) == "number"
end

function RoomRules.isFull(room: Room): boolean
	return room.Count >= RoomConfig.Size
end

-- The fullest room with a place left, so crews fill up. `tried` are codes to leave out.
function RoomRules.pick(listings: { Listing }, tried: { [string]: boolean }): Listing?
	local best: Listing? = nil
	for _, listing in listings do
		local room = listing.room
		if
			room.Open
			and not RoomRules.isFull(room)
			and not tried[listing.code]
			and (best == nil or room.Count > best.room.Count)
		then
			best = listing
		end
	end
	return best
end

return RoomRules
