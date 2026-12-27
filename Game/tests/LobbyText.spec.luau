--!strict
-- Spec for client/Ui/LobbyText. Run the whole file through execute_luau (Edit).
local StarterPlayer = game:GetService("StarterPlayer")
local LobbyText =
	require((StarterPlayer.StarterPlayerScripts :: any).Client.Ui.LobbyText:Clone()) :: any

local passed, failures = 0, {}
local function test(name: string, actual: string?, expected: string?)
	if actual == expected then
		passed += 1
	else
		table.insert(failures, `{name}: expected "{expected}", got "{actual}"`)
	end
end

test("no problem", LobbyText.getProblem(nil), nil)
test("a wrong code", LobbyText.getProblem("NotFound"), "No room has that code.")
test("a full room", LobbyText.getProblem("Full"), "That room is full.")
test("a new problem", LobbyText.getProblem("Other"), "That did not work. Try again.")

test("small letters", LobbyText.cleanCode("k7m2q9", 6), "K7M2Q9")
test("a pasted code", LobbyText.cleanCode(" K7M-2Q9\n", 6), "K7M2Q9")
test("too long", LobbyText.cleanCode("K7M2Q9XYZ", 6), "K7M2Q9")
test("nothing typed", LobbyText.cleanCode("", 6), "")

test("the crew", LobbyText.getCrewLine(2, 4), "Crew: 2 of 4")
test("who is ready", LobbyText.getReadyLine(1, 2), "1 of 2 ready")
test("your room", LobbyText.getBankLine(true, "Mango"), "Bank: you pick, it is your room")
test("their room", LobbyText.getBankLine(false, "Mango"), "Bank: Mango picks, it is their room")
test("nobody yet", LobbyText.getBankLine(false, nil), "Bank")

return `{passed} passed, {#failures} failed\n{table.concat(failures, "\n")}`
