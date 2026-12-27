"""Fills the empty space of a baked model's maps, which is black and darkens a small prop seen from far away.

    py -3 Art/kit/fill_empty.py <Name> [level] [maps]     after a bake: the PNG files and the GLB in Art/out/<Name>

maps is the start of the PNG files' names when it is not the model's own (Boots: LeftFoot).

Every empty pixel gets the colour of the nearest painted one. Painted pixels stay as they are. A pixel counts as empty
when its roughness is below level (0 to 255, default 120): pick it a little under the model's smoothest material, so the
darkened rim round each patch is filled too. The same as fill_empty_space in build/BananaPeel.py, for any model.
"""
import io
import json
import os
import struct
import sys

import numpy as np
from PIL import Image

ART = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    name, level = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 120
    maps = sys.argv[3] if len(sys.argv) > 3 else name
    folder = os.path.join(ART, "out", name)
    rough = np.array(Image.open(os.path.join(folder, f"{maps}_Rough.png")).convert("RGB"))[:, :, 1]
    empty = rough < level
    if empty.all() or not empty.any():
        sys.exit(f"{name}: level {level} marks {'every' if empty.all() else 'no'} pixel as empty; roughness runs from {rough.min()} to {rough.max()}")

    def fill(image):
        px, todo = np.array(image.convert("RGB")), empty.copy()
        assert px.shape[:2] == empty.shape, f"a map is {px.shape[:2]}, the roughness {empty.shape}"
        while todo.any():
            for axis, step in ((0, 1), (0, -1), (1, 1), (1, -1)):
                near, free = np.roll(px, step, axis), np.roll(todo, step, axis)
                take = todo & ~free
                px[take], todo = near[take], todo & ~take
        return Image.fromarray(px).convert(image.mode)

    for kind in ("Color", "Rough"):
        path = os.path.join(folder, f"{maps}_{kind}.png")
        with Image.open(path) as image:
            image.load()
        fill(image).save(path)
    path = os.path.join(folder, f"{name}.glb")
    with open(path, "rb") as f:
        data = f.read()
    size = struct.unpack_from("<I", data, 12)[0]
    doc, body = json.loads(data[20:20 + size]), data[20 + size + 8:]
    swap = {}
    for image in doc["images"]:
        view = doc["bufferViews"][image["bufferView"]]
        start = view.get("byteOffset", 0)
        if "Normal" in image.get("name", ""):        # its empty space is flat already
            continue
        out = io.BytesIO()
        fill(Image.open(io.BytesIO(body[start:start + view["byteLength"]]))).save(out, "PNG")
        swap[image["bufferView"]] = out.getvalue()
    packed = b""
    for i, view in enumerate(doc["bufferViews"]):
        start = view.get("byteOffset", 0)
        part = swap.get(i, body[start:start + view["byteLength"]])
        view["byteOffset"], view["byteLength"] = len(packed), len(part)
        packed += part + b"\0" * (-len(part) % 4)
    doc["buffers"][0]["byteLength"] = len(packed)
    head = json.dumps(doc, separators=(",", ":")).encode()
    head += b" " * (-len(head) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(head) + 8 + len(packed)))
        f.write(struct.pack("<I4s", len(head), b"JSON") + head + struct.pack("<I4s", len(packed), b"BIN\0") + packed)
    print(f"[fill] {name}: {int(empty.sum())} of {empty.size} pixels filled in Color, Rough and {len(swap)} GLB images")


if __name__ == "__main__":
    main()
