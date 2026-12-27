--!strict
-- The words of the menu and the room. No engine calls, so it can be tested
-- (spec: Game/tests/LobbyText.spec.luau).
export type Entering = "Play" | "Private" | "Code"

local PROBLEMS: { [string]: string } = {
	NotFound = "No room has that code.",
	Full = "That room is full.",
	Failed = "That did not work. Try again.",
}

local LobbyText = {
	title = "BANANA HEIST",
	play = "Play",
	playHint = "Join an open room or start your own",
	private = "Private room",
	privateHint = "Get a code for your friends",
	code = "Join with a code",
	codeHint = "Type a friend's room code",
	shop = "Shop",
	-- Under the button you pressed.
	Entering = table.freeze({ Play = "Finding a room...", Private = "Making your room..." }),

	joinTitle = "Join with a code",
	joinHint = "Ask your friend for their room's code.",
	join = "Join",
	joining = "Joining...",

	roomTitle = "Your room",
	roomCode = "Code",
	openRoom = "Open room: anyone can join",
	copyHint = "Press Ctrl+C", -- a game cannot copy by itself
	invite = "Invite friends",
	you = "You",
	ready = "Ready",
	notReady = "Not ready",
	emptyPlace = "Waiting for a player",
	bank = "Banana Savings Bank",
	picked = "Picked",
	nextBank = "Coming soon",
	locked = "Locked",
	leave = "Leave room",
	readyUp = "Ready up",
	startsIn = "Heist starts in",
	cancel = "Cancel",
}

function LobbyText.getProblem(problem: unknown): string?
	return if type(problem) == "string" then PROBLEMS[problem] or PROBLEMS.Failed else nil
end

-- What was typed or pasted, as it goes into the boxes.
function LobbyText.cleanCode(typed: string, length: number): string
	return (typed:upper():gsub("[^%w]", "")):sub(1, length)
end

function LobbyText.getCrewLine(players: number, places: number): string
	return `Crew: {players} of {places}`
end

function LobbyText.getReadyLine(ready: number, players: number): string
	return `{ready} of {players} ready`
end

-- `leader` is the name of the room's creator, nil while it is not known.
function LobbyText.getBankLine(isYou: boolean, leader: string?): string
	if isYou then
		return "Bank: you pick, it is your room"
	end
	return if leader then `Bank: {leader} picks, it is their room` else "Bank"
end

return LobbyText
