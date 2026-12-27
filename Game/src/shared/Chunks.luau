--!strict
-- How boxes fall into chunks. Pure rules, checked by tests/Chunks.spec.luau.
local Chunks = {}

local GROWTH = 1.15 -- how much bigger the chunks get at a time while there are too many

-- The area of a box's biggest side.
function Chunks.getFace(size: Vector3): number
	return math.max(size.X * size.Y, size.Y * size.Z, size.X * size.Z)
end

-- How many chunks along each side: about `chunkSize` big, and at most `most` together.
function Chunks.divide(size: Vector3, chunkSize: number, most: number): Vector3
	local edge = chunkSize
	while true do
		local count = (size / edge):Ceil()
		if count.X * count.Y * count.Z <= math.max(most, 1) then
			return count
		end
		edge *= GROWTH
	end
end

-- How many of the chunks each box gets, by the size of its biggest side. At least one each.
function Chunks.share(faces: { number }, most: number): { number }
	local total = 0
	for _, face in faces do
		total += face
	end
	local shares = {}
	for index, face in faces do
		shares[index] = math.max(math.floor(most * face / total), 1)
	end
	return shares
end

return Chunks
