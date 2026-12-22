#!/usr/bin/env python3
"""Prepare GLBs from the two *pinned synthetic* v7 metrology pieces; no authored site is exported."""
import argparse, hashlib, json, struct
from pathlib import Path

PINS = {"jamb": "a01954b69bd29b625411d3ca8ec9121cbf9b1d130d3da91effa0bb70d730b1ad", "control": "a97c26e26bc447ba7dfd848376d5806a60876f54784b88fab1ef75f2f68c19ba"}

def load_source(path, expected):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"{path.name}: source does not match pinned v7 bench")
    vertices, indices = [], []
    for line in data.decode("ascii").splitlines():
        tok = line.split()
        if tok and tok[0] == "v": vertices.append(tuple(map(float, tok[1:4])))
        if tok and tok[0] == "f": indices.extend(int(k)-1 for k in tok[1:4])
    if len(vertices) != 29882 or len(indices) != 59760*3:
        raise ValueError("unexpected fixture topology")
    return vertices, indices

def pad(b, ch=b"\0"):
    return b + ch * (-len(b) % 4)

def glb(vertices, indices, scale, backwards):
    # Rigid, handedness-preserving Z-up (right/in/up) -> Y-up (+X/-Z/+Y).
    # Backwards plant: rotate 180 around specimen's Y axis about center before scaling.
    xyz = [((120-x if backwards else x)*scale, z*scale, (y-60 if backwards else -y)*scale) for x,y,z in vertices]
    p = b"".join(struct.pack("<3f", *v) for v in xyz)
    f = b"".join(struct.pack("<H", i) for i in indices)
    data = p+f
    g = {"asset":{"version":"2.0","generator":"FPS Game G02 transfer calibration"},
         "scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"name":"Bench","mesh":0}],
         "meshes":[{"primitives":[{"attributes":{"POSITION":0},"indices":1,"mode":4}]}],
         "buffers":[{"byteLength":len(data)}],
         "bufferViews":[{"buffer":0,"byteOffset":0,"byteLength":len(p),"target":34962},
                        {"buffer":0,"byteOffset":len(p),"byteLength":len(f),"target":34963}],
         "accessors":[{"bufferView":0,"componentType":5126,"count":len(xyz),"type":"VEC3","min":list(map(min,zip(*xyz))),"max":list(map(max,zip(*xyz)))},
                      {"bufferView":1,"componentType":5123,"count":len(indices),"type":"SCALAR"}]}
    j=pad(json.dumps(g,separators=(",",":")).encode(),b" "); d=pad(data)
    return struct.pack("<4sII",b"glTF",2,28+len(j)+len(d))+struct.pack("<I4s",len(j),b"JSON")+j+struct.pack("<I4s",len(d),b"BIN\0")+d

if __name__ == "__main__":
    a=argparse.ArgumentParser()
    a.add_argument("bench",type=Path); a.add_argument("project",type=Path)
    args=a.parse_args()
    src = {k:load_source(args.bench/(k+".obj"),v) for k,v in PINS.items()}
    args.project.mkdir(parents=True,exist_ok=False)
    for name,typ,scale,rev in [("control","control",.001,False),("jamb","jamb",.001,False),("wrong_units","jamb",.010,False),("backwards","jamb",.001,True)]:
        (args.project/(name+".glb")).write_bytes(glb(*src[typ],scale,rev))
    (args.project/"project.godot").write_text('config_version=5\n[application]\nconfig/name="G02 import control"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
