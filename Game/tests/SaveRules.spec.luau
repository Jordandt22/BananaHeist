--!strict
-- Spec for server/Save/SaveRules. Run the whole file through execute_luau (Edit).
local SaveRules =
	require(game:GetService("ServerScriptService").Server.Save.SaveRules:Clone()) :: any

local passed, failures = 0, {}
local function test(name: string, actual: any, expected: any)
	if actual == expected then
		passed += 1
	else
		table.insert(failures, `{name}: expected {expected}, got {actual}`)
	end
end

local function record(money: any, session: any): any
	return { Schema = 1, Data = { Money = money }, Session = session }
end
local function session(token: string, expiresAt: number, studio: boolean?): any
	return { Token = token, ExpiresAt = expiresAt, Studio = studio }
end
local function claim(stored: any, studio: boolean?): string
	local _, result = SaveRules.claim(stored, session("me", 190, studio), 100)
	return result
end

local new = SaveRules.upgrade(nil)
test("a new player starts without money", new.Data.Money, 0)
test("a save keeps its money", SaveRules.upgrade(record(70)).Data.Money, 70)
test(
	"a save from before the shop owns nothing",
	next(SaveRules.upgrade(record(70)).Data.Owned),
	nil
)
test("a missing field gets its default", SaveRules.upgrade({ Schema = 1, Data = {} }).Data.Money, 0)
test("an unknown field is kept", SaveRules.upgrade({ Schema = 1, Data = { Old = 3 } }).Data.Old, 3)
for name, stored in
	{
		text = "x",
		["no data"] = { Schema = 1 },
		["no version"] = { Data = { Money = 5 } },
		["money as text"] = record("5"),
		["not a number"] = record(0 / 0),
		["below zero"] = record(-1),
		["items as text"] = { Schema = 1, Data = { Money = 5, Owned = "Fedora" } },
		["a newer version"] = { Schema = 99, Data = { Money = 5 } },
	} :: { [string]: any }
do
	test(`{name} is refused`, SaveRules.upgrade(stored), nil)
	test(`{name} is not claimed`, claim(stored), "Refused")
end

local steps = {
	[2] = function(data)
		data.Money *= 2
	end,
	[3] = function(data)
		data.Money += 1
	end,
}
local old = record(10)
test("migrations run in order", SaveRules.upgrade(old, 3, steps).Data.Money, 21)
test("the stored table is not changed", old.Data.Money, 10)
test("a missing migration refuses", SaveRules.upgrade(old, 4, steps), nil)
test("a migration that fails refuses", SaveRules.upgrade(old, 2, { [2] = error }), nil)

test("a new save can be opened", claim(nil), "Ready")
test("a closed save too", claim(record(5)), "Ready")
test("not one another server has open", claim(record(5, session("other", 101))), "Locked")
test("unless that server stopped", claim(record(5, session("other", 100))), "Ready")
test("your own is still yours", claim(record(5, session("me", 150))), "Ready")
test("Studio takes over from Studio", claim(record(5, session("other", 150, true)), true), "Ready")
test("a real server does not", claim(record(5, session("other", 150, true))), "Locked")
test("nor Studio from a real server", claim(record(5, session("other", 150)), true), "Locked")

test("ours", SaveRules.isOurs(record(5, session("me", 0)), "me"), true)
test("not ours", SaveRules.isOurs(record(5, session("other", 0)), "me"), false)
test("a closed or deleted save is not ours", SaveRules.isOurs(nil, "me"), false)

local function fine(value: any): boolean
	return SaveRules.findProblem(value) == nil
end
test("plain data is fine", fine({ Money = 5, Owned = { "a", "b" }, Worn = { Hat = "a" } }), true)
test("an empty table is fine", fine({}), true)
test("not a number is not", fine({ Money = 0 / 0 }), false)
test("endless is not", fine({ Money = math.huge }), false)
test("a vector is not", fine({ Place = Vector3.zero }), false)
test("a list with a gap is not", fine({ [1] = 1, [3] = 3 }), false)
test("a list with names is not", fine({ [1] = 1, a = 2 }), false)

return `{passed} passed, {#failures} failed\n` .. table.concat(failures, "\n")
