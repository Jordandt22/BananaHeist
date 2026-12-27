--!strict
-- Spec for server/Rooms/RoomRules. Run the whole file through execute_luau (Edit).
local RoomRules = require(game:GetService("ServerScriptService").Server.Rooms.RoomRules) :: any
local RoomConfig = require(game:GetService("ReplicatedStorage").Shared.Config.RoomConfig) :: any

local passed, failures = 0, {}
local function test(name: string, actual: any, expected: any)
	if actual == expected then
		passed += 1
	else
		table.insert(failures, `{name}: expected {expected}, got {actual}`)
	end
end

local random = Random.new(1)
local seen, allGood = {}, true
for _ = 1, 500 do
	local code = RoomRules.createCode(random)
	allGood = allGood and RoomRules.cleanCode(code) == code and not seen[code]
	seen[code] = true
end
test("new codes are valid and differ", allGood, true)

test("small letters are fine", RoomRules.cleanCode("bcd234"), "BCD234")
test("spaces and a dash are fine", RoomRules.cleanCode(" bcd-234 "), "BCD234")
test("too short", RoomRules.cleanCode("BCD23"), nil)
test("too long", RoomRules.cleanCode("BCD2345"), nil)
test("a letter that is never used", RoomRules.cleanCode("BCDA34"), nil)
test("signs", RoomRules.cleanCode("BCD%34"), nil)
test("nothing", RoomRules.cleanCode(nil), nil)
test("a number", RoomRules.cleanCode(234567), nil)
test("a very long text", RoomRules.cleanCode(string.rep(" ", 1e5) .. "BCD234"), nil)

local function room(count: number, open: boolean?): any
	return { Id = "server", Open = open ~= false, Count = count }
end
test("a room is a room", RoomRules.isRoom(room(1)), true)
test("nothing is not", RoomRules.isRoom(nil), false)
test("half a room is not", RoomRules.isRoom({ Id = "server" }), false)

local function pick(listings: { any }, tried: { [string]: boolean }?): string?
	local listing = RoomRules.pick(listings, tried or {})
	return listing and listing.code
end
local rooms = {
	{ code = "one", room = room(1) },
	{ code = "three", room = room(3) },
	{ code = "full", room = room(RoomConfig.Size) },
	{ code = "private", room = room(3, false) },
	{ code = "two", room = room(2) },
}
test("the fullest open room with a place", pick(rooms), "three")
test("not one that was tried", pick(rooms, { three = true }), "two")
test("no room at all", pick({}), nil)
test("only full ones", pick({ rooms[3] }), nil)

return `{passed} passed, {#failures} failed\n` .. table.concat(failures, "\n")
