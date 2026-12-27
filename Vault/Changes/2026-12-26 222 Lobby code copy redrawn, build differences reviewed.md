# Lobby code copy redrawn, build differences reviewed

UI Builder drafted the lobby ([[2026-12-26 212 Lobby UI approved]]) and listed by message where the build differs from the drawing.

**Redrawn: the room code's copy button.** A Roblox game cannot put text on the clipboard, so the approved "Copied" state could not be true.

- On a computer the button selects the code; the chip's edge and the small word "Code" turn yellow and the word reads "Press Ctrl+C" for 4 seconds.
- On a phone or with a controller there is no way to copy, so there is no copy button; the code is still shown and Invite friends does that job.
- Changed: the states sheet `55:261` (row "The room's code": computer, pressed, phone or controller, open room) and the phone room `55:179` (no copy button). Pictures `UI/Mockups/version-3-lobby-states.png` and `version-3-lobby-room-phone.png` are replaced.
- This changes a small state of a look the creator approved, for a technical reason. The creator is told and can ask for something else.

**Also fixed:** the bank's longer name had made its card a little wider than its picture on the phone room and the states sheet. The picture now fills the card on all four frames; the room pictures are replaced.

**Reviewed and fine as UI Builder built them** (not drawn):

1. While the game looks for a room: the menu dimmed, the pressed button's second line reading "Finding a room...", "Making your room..." or "Joining...". If Play or Private room fails, a red line under the menu.
2. The join panel grows by 24 px when it shows its red line.
3. The bank cards cannot be pressed while there is only one bank.
4. On a small phone (375 high) the crew rows are 33 high instead of 38.

**Asked of the UI Builder** (also sent by message): the red line under the menu in the same red, size and weight as the join panel's; buttons stay 44 high or more on the small phone; the picked bank card keeps its yellow edge though it cannot be pressed. The words are Ideas & Docs's to change.
