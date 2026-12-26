"""Build BananaHeist's character animations with the fwjelaa animation kit, keeping them in this folder.

    py -3 Art/animations/make.py make R15_PickaxeSwing
    py -3 Art/animations/make.py sheet R15_PickaxeSwing side --frames 0,9,18,25,27,30,47
    py -3 Art/animations/make.py video R15_PickaxeSwing back
    py -3 Art/animations/make.py all

Takes the same commands as the kit's own runner (kit/run.py). The kit stays where it is: only its anims/ and
out/ folders are swapped for anims/ and out/ here, so the animation scripts and every export (the .rbxmx to
upload, the .json and .luau, contact sheets, videos, .blend files) live in the game's Art folder, which Studio may
upload from. Scripts here can still import the kit's shared helpers (_lib, _r15 and so on); a helper with the
same name in anims/ here wins.

Set ANIMKIT to the kit's folder if it moves. Method by fwjelaa (FWJ STUDIOS).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.environ.get("ANIMKIT") or os.path.join(
    os.path.expanduser("~"), "OneDrive", "Desktop", "Dev", "Tools",
    "Roblox-Animations-by-fwjelaa", "Roblox-Animations-by-fwjelaa",
)
if not os.path.isfile(os.path.join(KIT, "kit", "run.py")):
    sys.exit(f"The fwjelaa animation kit isn't at {KIT}. Set ANIMKIT to its folder.")

sys.path.insert(0, os.path.join(KIT, "kit"))
import run  # noqa: E402  (the kit's headless runner)

# Runs inside Blender before each command: point the kit's live module at this folder.
SETUP = (
    f"sys.path.append({os.path.join(KIT, 'anims')!r})\n"
    f"live.ANIMS = {os.path.join(HERE, 'anims')!r}\n"
    f"live.OUT = {os.path.join(HERE, 'out')!r}\n"
)
_blender = run.blender
run.blender = lambda code: _blender(SETUP + code)
run.PACK = HERE  # where `all` finds anims/*.py and `compare`/`ref` write their pictures

if __name__ == "__main__":
    run.main()
