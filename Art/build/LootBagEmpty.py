"""The loot bag before any bananas are in it: worn from the start of a heist, flat and saggy. Hangs from the same two rings as
the full bag, so the full bag's Strap fits it.

    py -3 Art/kit/make.py LootBagEmpty [--bake]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import LootBag  # noqa: E402

TEX_SIZE = LootBag.TEX_SIZE
PREVIEW_RES = LootBag.PREVIEW_RES
VIEWS = LootBag.VIEWS


def build(out_dir):
    return LootBag.build(out_dir, empty=True)
