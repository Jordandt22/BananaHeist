"""Prints where both duffles and the strap hang, as Roblox CFrames on the 4.8 stud monkey standing at the origin, feet at 0,
looking along -Z. From the project folder: py -3 Art/kit/duffle_place.py. Run it again after a bake or a new WORN_AT."""
import json, struct, sys, math, re
import numpy as np
src=open("Art/build/LootBag.py",encoding="utf8").read()
def glb(p):
    raw=open(p,"rb").read(); n=struct.unpack_from("<I",raw,12)[0]; js=json.loads(raw[20:20+n]); out={}
    for nd in js["nodes"]:
        if "mesh" not in nd: continue
        assert not any(k in nd for k in ("rotation","matrix","scale")), nd
        a=[js["accessors"][q["attributes"]["POSITION"]] for q in js["meshes"][nd["mesh"]]["primitives"]]
        t=np.array(nd.get("translation",[0,0,0]))
        lo=np.min([x["min"] for x in a],0)+t; hi=np.max([x["max"] for x in a],0)+t       # glTF: x, z up as y, -y as z
        tris=sum(js["accessors"][q["indices"]]["count"]//3 for q in js["meshes"][nd["mesh"]]["primitives"])
        out[nd["name"]]=(lo,hi,tris)
    return out
def num(name): return re.search(rf"^{name}\s*=\s*([^#\n]+)",src,re.M).group(1).strip()
env={"math":math}
for l in src.splitlines():
    if re.match(r"^[A-Z][A-Z_, ]*=",l) and "os." not in l:
        try: exec(l,env)
        except Exception as e: pass
W0,TURN,RY,K=env["WORN_AT"],env["WORN_TURN"],env["RY"],env["K"]
T=lambda v:(lambda m:(m.__setitem__((slice(0,3),3),v),m)[1])(np.eye(4))
def rot(a,ax):
    c,s=math.cos(a),math.sin(a); m=np.eye(4); i,j={"x":(1,2),"y":(2,0),"z":(0,1)}[ax]; m[i,i]=m[j,j]=c; m[i,j]=-s; m[j,i]=s; return m
full=glb("Art/out/LootBag/LootBag.glb"); empty=glb("Art/out/LootBagEmpty/LootBagEmpty.glb")
lo,hi,_=full["LootBag"]; mid=(lo[1]+hi[1])/2
W=T([W0[0],W0[1]+RY*K,W0[2]])@rot(math.radians(-TURN),"y")@rot(math.pi,"z")@T([0,0,-mid])
M=np.eye(4); M[:3,:3]=[[-1,0,0],[0,0,1],[0,1,0]]
R=M@W@np.linalg.inv(M)
for f in (full,empty):
    for n,(lo,hi,t) in f.items():
        c=(lo+hi)/2; r=np.array([-c[0],c[1],-c[2]])     # glTF (x,z,-y) to Roblox (-x,z,y)
        P=R@T(r); s=hi-lo
        print(f"{n}: {t} triangles, size {s[0]:.3f} {s[1]:.3f} {s[2]:.3f}, own middle {np.round(r,4).tolist()}")
        print("  CFrame.new("+", ".join(f"{v:.5f}" for v in [*P[:3,3],*P[:3,:3].ravel()])+")")
