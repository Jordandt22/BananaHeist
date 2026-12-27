--!strict
-- Spec for Shared/Money. Run the whole file through execute_luau (Edit).
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared"):Clone() :: any
local Money = require(Shared.Money) :: any

local passed, failures = 0, {}
local function test(amount: number, expected: string)
	local actual = Money.format(amount)
	if actual == expected then
		passed += 1
	else
		table.insert(failures, `{amount}: expected {expected}, got {actual}`)
	end
end

test(0, "$0")
test(50, "$50")
test(300, "$300")
test(1500, "$1,500")
test(123456, "$123,456")
test(1000000, "$1,000,000")
test(-1500, "-$1,500")

return `{passed} passed, {#failures} failed\n` .. table.concat(failures, "\n")
