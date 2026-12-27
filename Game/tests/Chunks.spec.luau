--!strict
-- Spec for shared/Chunks. Run the whole file through execute_luau (Edit).
local Chunks = require(game:GetService("ReplicatedStorage").Shared.Chunks:Clone()) :: any

local passed, failures = 0, {}
local function test(name: string, actual: any, expected: any)
	if actual == expected then
		passed += 1
	else
		table.insert(failures, `{name}: expected {expected}, got {actual}`)
	end
end
local function count(size: Vector3, most: number): number
	local sides = Chunks.divide(size, 1, most)
	return sides.X * sides.Y * sides.Z
end

test("a small box is one chunk", Chunks.divide(Vector3.one * 0.5, 1, 30), Vector3.one)
test("a pane is one deep", Chunks.divide(Vector3.new(4, 3, 0.1), 1, 30), Vector3.new(4, 3, 1))
for _, size in { Vector3.new(38, 3.5, 2.5), Vector3.new(8, 8, 1), Vector3.new(0.05, 90, 0.05) } do
	test(`never too many for {size}`, count(size, 30) <= 30, true)
	test(`but enough for {size}`, count(size, 30) >= 8, true)
	test(`one if there is no room for {size}`, count(size, 0), 1)
end

test("the biggest side", Chunks.getFace(Vector3.new(4, 5, 0.1)), 20)
test("lying flat", Chunks.getFace(Vector3.new(4, 0.5, 3)), 12)

local shares = Chunks.share({ 30, 10, 0.1 }, 20)
test("a big side gets most", shares[1], 14)
test("a smaller one less", shares[2], 4)
test("a tiny one still gets one", shares[3], 1)
test("nothing broken, nothing shared", #Chunks.share({}, 20), 0)

return `{passed} passed, {#failures} failed\n{table.concat(failures, "\n")}`
