--!strict
-- What a player's save looks like, and who may write it. Pure rules, checked by
-- tests/SaveRules.spec.luau.
--
-- A record in the store: Schema (number), Data (what we keep) and, while someone plays, Session: which
-- server has it open and until when. Only that server may write it.
-- To change the shape of Data: raise SCHEMA and add MIGRATIONS[new number]. A new field only needs a
-- default in newData.
local SaveRules = {}

export type Data = {
	Money: number,
	Owned: { [string]: boolean }, -- item Ids from ShopConfig, each true
	Worn: { [string]: string }, -- slot Id: item Id
}
export type Session = { Token: string, ExpiresAt: number, Studio: boolean? }
export type Record = { Schema: number, Data: Data, Session: Session? }
export type ClaimResult = "Ready" | "Locked" | "Refused"

type Migrations = { [number]: (data: any) -> () }

local SCHEMA = 1
local MIGRATIONS: Migrations = {} -- [n] changes data of version n - 1 into version n
local MAX_DEPTH = 16

SaveRules.SCHEMA = SCHEMA

function SaveRules.newData(): Data
	return { Money = 0, Owned = {}, Worn = {} }
end

function SaveRules.copy<T>(value: T): T
	if type(value) ~= "table" then
		return value
	end
	local copied: any = {}
	for key, item in value :: any do
		copied[key] = SaveRules.copy(item)
	end
	return copied
end

-- Adds what is missing and never replaces anything.
local function addMissing(data: any, defaults: any)
	for key, default in defaults do
		if data[key] == nil then
			data[key] = SaveRules.copy(default)
		end
	end
end

-- Brings a stored record up to date, or says why it cannot be used. A player without one is new.
-- `schema` and `migrations` are only passed by the spec.
function SaveRules.upgrade(
	stored: any,
	schema: number?,
	migrations: Migrations?
): (Record?, string?)
	local wanted, steps = schema or SCHEMA, migrations or MIGRATIONS
	if stored == nil then
		return { Schema = wanted, Data = SaveRules.newData(), Session = nil }, nil
	end
	if
		type(stored) ~= "table"
		or type(stored.Schema) ~= "number"
		or type(stored.Data) ~= "table"
	then
		return nil, "damaged"
	end
	if stored.Schema > wanted then
		return nil, "from a newer version of the game"
	end
	local data = SaveRules.copy(stored.Data)
	for version = stored.Schema + 1, wanted do
		local step = steps[version]
		if not step then
			return nil, `no migration to version {version}`
		end
		local ok, err = pcall(step, data)
		if not ok then
			return nil, `migration to version {version} failed: {err}`
		end
	end
	addMissing(data, SaveRules.newData())
	local money = data.Money
	if type(money) ~= "number" or money ~= money or money < 0 or money == math.huge then
		return nil, "damaged"
	end
	if type(data.Owned) ~= "table" or type(data.Worn) ~= "table" then
		return nil, "damaged"
	end
	return { Schema = wanted, Data = data, Session = stored.Session }, nil
end

-- What to write to open a save for this session, or nil when it must be left alone. A session that
-- another Studio test left behind does not count in Studio.
function SaveRules.claim(
	stored: any,
	session: Session,
	now: number
): (Record?, ClaimResult, string?)
	local record, problem = SaveRules.upgrade(stored)
	if not record then
		return nil, "Refused", problem
	end
	local open: any = record.Session
	if
		type(open) == "table"
		and open.Token ~= session.Token
		and type(open.ExpiresAt) == "number"
		and open.ExpiresAt > now
		and not (open.Studio == true and session.Studio == true)
	then
		return nil, "Locked", nil
	end
	record.Session = session
	return record, "Ready", nil
end

-- Whether the stored record is still open for this session.
function SaveRules.isOurs(stored: any, token: string): boolean
	return type(stored) == "table"
		and type(stored.Session) == "table"
		and stored.Session.Token == token
end

-- The first thing the store cannot keep, or nil.
function SaveRules.findProblem(value: any, path: string?, depth: number?): string?
	local where, level = path or "Data", depth or 0
	local kind = type(value)
	if kind == "number" then
		local fine = value == value and math.abs(value) ~= math.huge
		return if fine then nil else `{where} is not a normal number`
	elseif kind == "string" or kind == "boolean" then
		return nil
	elseif kind ~= "table" then
		return `{where} is a {typeof(value)}`
	elseif level >= MAX_DEPTH then
		return `{where} is nested too deep`
	end
	local count, named = 0, false
	for key, item in value do
		count += 1
		if type(key) == "string" then
			named = true
		elseif type(key) ~= "number" then
			return `{where} has a {typeof(key)} as key`
		end
		local problem = SaveRules.findProblem(item, `{where}.{key}`, level + 1)
		if problem then
			return problem
		end
	end
	local listed = #value
	if (named and listed > 0) or (not named and listed ~= count) then
		return `{where} is a list with gaps or names`
	end
	return nil
end

return SaveRules
