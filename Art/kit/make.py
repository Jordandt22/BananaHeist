"""Builds a BananaHeist model end to end: decals (Pillow), Blender build and previews, then a compare sheet.

    py -3 kit/make.py Banana                  # build + previews + out/RustyPickaxe/compare.png
    py -3 kit/make.py Banana --bake           # also bake Color/Normal/Rough and export the GLB

Set BLENDER to use a Blender other than 5.3 in its default place.
"""
import importlib.util
import os
import subprocess
import sys

KIT = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(KIT)
BLENDER = os.environ.get("BLENDER", r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    name, flags = sys.argv[1], sys.argv[2:]
    out = os.path.join(ART, "out", name)
    os.makedirs(out, exist_ok=True)

    spec = importlib.util.spec_from_file_location(name, os.path.join(ART, "build", f"{name}.py"))
    model = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(model)
    if hasattr(model, "decals"):
        model.decals(out)

    cmd = [BLENDER, "-b", "--factory-startup", "--python-exit-code", "1",
           "-P", os.path.join(KIT, "blender_entry.py"), "--", name, *flags]
    result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    log = result.stdout + result.stderr
    with open(os.path.join(out, "blender.log"), "w", encoding="utf-8") as f:
        f.write(log)
    for line in log.splitlines():
        if line.startswith(("[make]", "[dsart]", "Traceback", "Error")) or "Error:" in line:
            print(line)
    if result.returncode != 0:
        print(log[-3000:])
        sys.exit(f"Blender failed ({result.returncode}); full log in {out}\\blender.log")

    sys.path.insert(0, KIT)
    import compare

    stage = "baked" if "--bake" in flags else "paint"
    print("[make] compare sheet:", compare.sheet(name, stage))


if __name__ == "__main__":
    main()
