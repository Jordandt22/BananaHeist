--!strict
return table.freeze({
	-- Players arrive in the menu. Without it every server is a room by itself, and the crew gathers behind
	-- the van.
	HasLobby = true,

	Size = 4, -- players; the place's own limit has to be the same
	CodeLength = 6,
	CodeLetters = "BCDFGHJKMNPQRSTVWXYZ23456789", -- nothing that looks alike, and no vowels: no words
})
