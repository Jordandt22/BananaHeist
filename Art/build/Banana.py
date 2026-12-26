"""Sample model that proves the pipeline: a single banana, 1.6 studs long. Copy it to start a new model.

    py -3 Art/kit/make.py Banana [--bake]
"""
import math

TEX_SIZE = 512


def build(out_dir):
    import dsart as ds  # inside build(): make.py loads this file outside Blender first

    peel = ds.Graph("Peel")
    peel.finish(peel.ramp(peel.noise(scale=6.0), [(0.35, "#f2c318"), (0.65, "#ffd83b")]), 0.45)
    tip = ds.Graph("Tip")
    tip.finish("#4a3315", 0.8)

    # a curved bar in the XZ plane: thick in the middle, narrow at both ends
    samples = []
    for i in range(13):
        t = i / 12
        x = -0.8 + 1.6 * t
        mid = 0.55 * (2 * t - 1) ** 2
        half = 0.05 + 0.15 * math.sin(math.pi * t) ** 0.6
        samples.append((x, mid + half, mid - half))
    rings = ds.path_rings(samples, lambda x, h: h, lambda d, h: min(d, h) * 0.3)
    banana = ds.loft("Banana", rings, mats=[1] + [0] * 10 + [1])
    ds.set_materials(banana, [peel.mat, tip.mat])
    ds.smooth(banana)
    return banana
