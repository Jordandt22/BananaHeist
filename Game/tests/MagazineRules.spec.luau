--!strict
-- Spec for server/Services/MagazineRules. Run the whole file through execute_luau (Edit).
local MagazineRules =
	require(game:GetService("ServerScriptService").Server.Services.MagazineRules:Clone()) :: any

local passed, failures = 0, {}
local function test(name: string, actual: any, expected: any)
	if actual == expected then
		passed += 1
	else
		table.insert(failures, `{name}: expected {expected}, got {actual}`)
	end
end
local function reload(loaded: number, spare: number): string
	return table.concat({ MagazineRules.reload(loaded, spare, 6) }, "/")
end

test("an empty gun can reload", MagazineRules.canReload(0, 6, 6), true)
test("a half full gun can reload", MagazineRules.canReload(3, 6, 6), true)
test("a full gun cannot", MagazineRules.canReload(6, 6, 6), false)
test("not without spare shots", MagazineRules.canReload(0, 0, 6), false)
test("an empty gun takes the whole magazine", reload(0, 6), "6/0")
test("shots left in the gun are kept", reload(2, 6), "6/2")
test("a last few shots", reload(1, 3), "4/0")
test("nothing changes in a full gun", reload(6, 6), "6/6")

return `{passed} passed, {#failures} failed\n` .. table.concat(failures, "\n")
