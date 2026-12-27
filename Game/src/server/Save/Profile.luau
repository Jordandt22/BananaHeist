--!strict
-- One player's save while they play: opened, written now and then, and closed. The store is passed in,
-- so tests/Profile.spec.luau can use a pretend one.
-- Every write checks that this server still has the save open, so an old server can never write over
-- newer progress. A save that could not be opened gives no profile, so there is nothing to write.
local HttpService = game:GetService("HttpService")

local SaveRules = require(script.Parent.SaveRules)

export type Store = {
	UpdateAsync: (
		self: any,
		key: string,
		transform: (stored: any, info: any) -> (any, { number }?)
	) -> any,
}
export type Options = {
	store: Store,
	key: string,
	userId: number,
	studio: boolean,
	leaseSeconds: number, -- a server that stops writing loses the save after this long; closing keeps
	-- trying for as long, because after it nothing is left to try again
	lockedTries: number, -- while another server has it open
	lockedSeconds: number, -- between those; the first few follow faster, for a player from another server
	failedTries: number, -- when the store gives an error
	isWanted: (() -> boolean)?, -- false once the player has left
	wait: ((seconds: number) -> ())?, -- the spec passes its own
	now: (() -> number)?,
}

local QUICK_TRIES = 3
local QUICK_SECONDS = 1

local Profile = {}
Profile.__index = Profile

export type Profile = typeof(setmetatable(
	{} :: {
		data: SaveRules.Data,
		isOpen: boolean, -- false: closed, or another server took over
		options: Options,
		token: string,
		writing: boolean,
	},
	Profile
))

local function pause(options: Options, seconds: number)
	local wait = options.wait or task.wait
	wait(seconds)
end

local function getBackoff(try: number): number
	return math.min(2 ^ (try - 1), 8) * (0.75 + math.random() * 0.5)
end

local function createSession(options: Options, token: string): SaveRules.Session
	local now = options.now or os.time
	return {
		Token = token,
		ExpiresAt = now() + options.leaseSeconds,
		Studio = if options.studio then true else nil,
	}
end

-- Yields. Returns nothing when the save could not be opened, and why.
function Profile.open(options: Options): (Profile?, string?)
	local token = HttpService:GenerateGUID(false)
	local now = options.now or os.time
	local lockedTries, failedTries = 0, 0
	while options.isWanted == nil or options.isWanted() do
		local record: SaveRules.Record?, result: SaveRules.ClaimResult, problem: string?
		local ok, err = pcall(function()
			options.store:UpdateAsync(options.key, function(stored)
				record, result, problem =
					SaveRules.claim(stored, createSession(options, token), now())
				if not record then
					return nil -- leaves the store as it is
				end
				return record, { options.userId }
			end)
		end)
		if not ok then
			failedTries += 1
			if failedTries >= options.failedTries then
				return nil, `the store failed: {err}`
			end
			pause(options, getBackoff(failedTries))
		elseif record then
			return setmetatable({
				data = SaveRules.copy(record.Data),
				isOpen = true,
				options = options,
				token = token,
				writing = false,
			}, Profile),
				nil
		elseif result == "Refused" then
			return nil, `the save is {problem}`
		else
			lockedTries += 1
			if lockedTries >= options.lockedTries then
				return nil, "another server has it open"
			end
			pause(
				options,
				if lockedTries <= QUICK_TRIES then QUICK_SECONDS else options.lockedSeconds
			)
		end
	end
	return nil, "the player left"
end

-- Writes the data as it is now. Yields. `close` also gives the save free for the next server; after
-- that nothing is written any more. Returns whether it worked.
function Profile.write(self: Profile, close: boolean): boolean
	local options = self.options
	while self.writing do
		pause(options, 0.1)
	end
	if not self.isOpen then
		return false
	end
	local problem = SaveRules.findProblem(self.data)
	if problem then
		warn(`Not saving {options.key}: {problem}`) -- the last good save stays
		return false
	end
	self.writing = true
	local data = SaveRules.copy(self.data) -- it may change while we wait
	local now = options.now or os.time
	local started, try = now(), 0
	local saved = false
	while true do
		try += 1
		local ours = false
		local ok, err = pcall(function()
			options.store:UpdateAsync(options.key, function(stored)
				ours = SaveRules.isOurs(stored, self.token)
				if not ours then
					return nil
				end
				local record: SaveRules.Record = {
					Schema = SaveRules.SCHEMA,
					Data = data,
					Session = if close then nil else createSession(options, self.token),
				}
				return record, { options.userId }
			end)
		end)
		if ok then
			saved = ours
			if not ours then
				-- Closing twice looks like this too: the first try landed although it gave an error.
				if not (close and try > 1) then
					warn(`{options.key} was opened by another server; this one stops saving it`)
				end
				self.isOpen = false
			end
			break
		end
		warn(`Saving {options.key} failed ({try}): {err}`)
		local givesUp = if close
			then now() - started >= options.leaseSeconds
			else try >= options.failedTries
		if givesUp then
			break
		end
		pause(options, getBackoff(try))
	end
	if close then
		self.isOpen = false
	end
	self.writing = false
	return saved
end

return Profile
