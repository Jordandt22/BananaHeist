--!strict
-- Spec for server/Save/Profile, with a pretend store and clock. Run the whole file through execute_luau
-- (Edit). The warnings in the output belong to it.
local HttpService = game:GetService("HttpService")
local Profile =
	require((game:GetService("ServerScriptService").Server.Save:Clone() :: any).Profile) :: any

local passed, failures = 0, {}
local function test(name: string, actual: any, expected: any)
	if actual == expected then
		passed += 1
	else
		table.insert(failures, `{name}: expected {expected}, got {actual}`)
	end
end

-- `fail` lists what the next requests do: "error", "landed" (it is written, but gives an error) or "ok".
local function createStore(first: any): any
	local store = { value = first, fail = {} :: { string }, writes = 0, during = nil :: any }
	function store:UpdateAsync(_: string, transform: any)
		local fate = table.remove(self.fail, 1) or "ok"
		if fate == "error" then
			error("502: down")
		end
		-- As text, like the real store: no table is shared with the game.
		local stored = if self.value then HttpService:JSONDecode(self.value) else nil
		local value = transform(stored)
		if self.during then
			self.during()
		end
		if value ~= nil then
			self.value = HttpService:JSONEncode(value)
			self.writes += 1
		end
		if fate == "landed" then
			error("504: no answer")
		end
	end
	function store:read(): any
		return HttpService:JSONDecode(self.value)
	end
	return store
end

local clock = 1000
local function options(store: any, changes: { [string]: any }?): any
	local made: { [string]: any } = {
		store = store,
		key = "Test",
		userId = 1,
		studio = false,
		leaseSeconds = 90,
		lockedTries = 23,
		lockedSeconds = 5,
		failedTries = 4,
		wait = function(seconds: number)
			clock += seconds
		end,
		now = function()
			return clock
		end,
	}
	for key, value in changes or {} :: { [string]: any } do
		made[key] = value
	end
	return made
end

do
	local store = createStore()
	local profile = Profile.open(options(store))
	profile.data.Money = 150
	test("writing works", profile:write(false), true)
	test("the money is stored", store:read().Data.Money, 150)
	test("it stays open", store:read().Session.Token, profile.token)
	profile.data.Money = 200
	test("closing works", profile:write(true), true)
	test("closing stores too", store:read().Data.Money, 200)
	test("and gives it free", store:read().Session, nil)
	profile.data.Money = 999
	test("nothing is written after that", profile:write(false), false)
	test("so the money stays", store:read().Data.Money, 200)
	test("the next visit has it", Profile.open(options(store)).data.Money, 200)
end
do
	local store = createStore()
	store.fail = { "error", "error", "error", "error" }
	local profile, problem = Profile.open(options(store))
	test("a store that is down gives no profile", profile, nil)
	test("and says so", problem ~= nil, true)
	test("and nothing is written", store.writes, 0)
end
do
	local store = createStore()
	store.fail = { "landed" }
	test("an answer that got lost is no problem", Profile.open(options(store)) ~= nil, true)
end
do
	local store = createStore()
	local old = Profile.open(options(store))
	old.data.Money = 50
	old:write(false)
	local from = clock
	local new = Profile.open(options(store))
	test("a crashed server's save opens after its lease", new ~= nil and new.data.Money, 50)
	test("not before", clock - from > 89.9, true)
	old.data.Money = 9999
	test("the old server cannot write any more", old:write(false), false)
	test("it knows it lost the save", old.isOpen, false)
	test("the money is untouched", store:read().Data.Money, 50)
	test("the new one can", new:write(true), true)
end
do
	local store = createStore()
	local other = Profile.open(options(store))
	local profile = Profile.open(options(store, {
		wait = function(seconds: number)
			clock += seconds
			other:write(false) -- the other server is alive
		end,
	}))
	test("a save that stays open elsewhere is not opened", profile, nil)
	test("the other server keeps it", other.isOpen, true)
	local gone = Profile.open(options(store, {
		isWanted = function()
			return false
		end,
	}))
	test("nor for someone who left", gone, nil)
end
do
	local store = createStore()
	local other = Profile.open(options(store))
	local from = clock
	local profile = Profile.open(options(store, {
		wait = function(seconds: number)
			clock += seconds
			other:write(true)
		end,
	}))
	test("a player from another server gets their save", profile ~= nil, true)
	test("without a long wait", clock - from <= 1, true)
end
do
	local store = createStore()
	local profile = Profile.open(options(store))
	profile.data.Money = 80
	store.fail = { "error", "ok" }
	test("a failed write is tried again", profile:write(false), true)
	test("and lands", store:read().Data.Money, 80)
	store.fail = { "error", "error", "error", "error" }
	profile.data.Money = 90
	test("or fails", profile:write(false), false)
	test("the save stays open for the next try", profile.isOpen, true)
	test("which works", profile:write(false) and store:read().Data.Money, 90)
	store.fail = { "error", "error", "error", "error", "error", "error", "landed" }
	profile:write(true)
	test("closing keeps trying, also after a lost answer", store:read().Session, nil)
	test("with the money", store:read().Data.Money, 90)
end
do
	local store = createStore()
	local profile = Profile.open(options(store))
	store.fail = table.create(1000, "error")
	test("closing gives up in the end", profile:write(true), false)
end
do
	local store = createStore()
	local profile = Profile.open(options(store))
	profile.data.Money = 0 / 0
	local writes = store.writes
	test("broken data is not written", profile:write(false), false)
	test("the store is not even asked", store.writes, writes)
	profile.data.Money = 10
	store.during = function()
		profile.data.Money = 60 -- earned while saving
	end
	profile:write(false)
	store.during = nil
	test("a change while saving is not half stored", store:read().Data.Money, 10)
	profile:write(false)
	test("and comes along the next time", store:read().Data.Money, 60)
end
do
	local store = createStore('{"Schema":99,"Data":{"Money":70}}')
	test("a save from a newer version is not opened", Profile.open(options(store)), nil)
	test("and not touched", store.value, '{"Schema":99,"Data":{"Money":70}}')
end

return `{passed} passed, {#failures} failed\n` .. table.concat(failures, "\n")
