"""Finds triangles that share texels in a baked GLB (they would paint over each other): py -3 Art/kit/uvcheck.py <file.glb> [size]"""
import json, struct, sys
import numpy as np
raw = open(sys.argv[1], "rb").read(); N = int(sys.argv[2]) if len(sys.argv) > 2 else 1024
n = struct.unpack_from("<I", raw, 12)[0]; js = json.loads(raw[20:20 + n]); blob = raw[20 + n + 8:]
def acc(i):
    a = js["accessors"][i]; v = js["bufferViews"][a["bufferView"]]
    t = {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}[a["componentType"]]; k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
    return np.frombuffer(blob, t, a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
for m in js["meshes"]:
    for p in m["primitives"]:
        P, U, I = acc(p["attributes"]["POSITION"]), acc(p["attributes"]["TEXCOORD_0"]).astype(float) * N, acc(p["indices"]).reshape(-1, 3)
        owner = np.full((N, N), -1); hits = {}
        for t, tri in enumerate(I):
            a, b, c = U[tri]; mid = (a + b + c) / 3
            d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if abs(d) < 1e-6: continue
            lo = np.floor(np.minimum(np.minimum(a, b), c)).astype(int); hi = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int)
            X, Y = np.meshgrid(np.arange(max(lo[0], 0), min(hi[0], N)), np.arange(max(lo[1], 0), min(hi[1], N)))
            if not X.size: continue
            x, y = X + .5, Y + .5
            w1 = ((x - a[0]) * (c[1] - a[1]) - (y - a[1]) * (c[0] - a[0])) / d; w2 = ((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / d
            e = 1e-4; ok = (w1 > e) & (w2 > e) & (w1 + w2 < 1 - e)
            for xx, yy in zip(X[ok], Y[ok]):
                o = owner[yy, xx]
                if o >= 0: hits.setdefault((o, t), 0); hits[(o, t)] += 1
                owner[yy, xx] = t
        print(m.get("name"), "triangles", len(I), "| overlapping texels", sum(hits.values()), "pairs", len(hits))
        groups = {}
        for (a, b), k in hits.items():
            ca, cb = P[I[a]].mean(0), P[I[b]].mean(0)
            key = (tuple(np.round(ca / 0.4) * 0.4), tuple(np.round(cb / 0.4) * 0.4))
            g = groups.setdefault(key, [0, ca, cb]); g[0] += k
        for g in sorted(groups.values(), key=lambda g: -g[0])[:25]:
            print("  %4d texels: (%.2f %.2f %.2f) with (%.2f %.2f %.2f)" % (g[0], *g[1], *g[2]))
