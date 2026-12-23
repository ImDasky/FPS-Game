"""Canonical native physical triangle comparison, allowing only intended UV/material splits."""
import hashlib,io,json,struct
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent
prior=ROOT.parent/"F-BRICK-001-R2"/"prefab/art/f_brick_001.glb"
new=ROOT/"prefab/art/f_brick_001.glb"
def read(path):
    with path.open("rb") as f:
        magic,version,total=struct.unpack("<4sII",f.read(12))
        assert magic==b"glTF" and version==2 and total==path.stat().st_size
        n,k=struct.unpack("<I4s",f.read(8));assert k==b"JSON"
        g=json.loads(f.read(n));n,k=struct.unpack("<I4s",f.read(8));assert k==b"BIN\x00"
        raw=f.read(n)
    def accessor(index):
        a=g["accessors"][index]; v=g["bufferViews"][a["bufferView"]]
        fmt="<"+{5121:"B",5123:"H",5125:"I",5126:"f"}[a["componentType"]]*{"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4}[a["type"]]
        size=struct.calcsize(fmt);stride=v.get("byteStride",size)
        start=v.get("byteOffset",0)+a.get("byteOffset",0)
        return [struct.unpack_from(fmt,raw,start+stride*i) for i in range(a["count"])]
    pcounts=0; meshes={}
    for m in g["meshes"]:
        tri=[]
        norms=[]
        for e in m["primitives"]:
            pcounts+=1
            v=accessor(e["attributes"]["POSITION"]);n=accessor(e["attributes"]["NORMAL"])
            idx=[i[0] for i in accessor(e["indices"])]
            for j in range(0,len(idx),3):
                ids=idx[j:j+3]
                pos=[v[i] for i in ids]
                nn=[(v[i],n[i]) for i in ids]
                # Winding must also agree; cyclic rotation is the only canonical reordering.
                tri.append(min(tuple(pos[z:]+pos[:z]) for z in range(3)))
                norms.append(min(tuple(nn[z:]+nn[:z]) for z in range(3)))
        meshes[m["name"]]={"position_triangles":sorted(tri),"normal_triangles":sorted(norms)}
    def node(n):
        return {"matrix":n.get("matrix"),"translation":n.get("translation"),"rotation":n.get("rotation"),
            "scale":n.get("scale"),"mesh":g["meshes"][n["mesh"]]["name"] if "mesh" in n else None,
            "children":[g["nodes"][j]["name"] for j in n.get("children",[])]}
    def pixels(t):
        imi=g["images"][g["textures"][t]["source"]]
        v=g["bufferViews"][imi["bufferView"]]
        off=v.get("byteOffset",0)
        return list(Image.open(io.BytesIO(raw[off:off+v["byteLength"]])).size)
    maps={}
    for m in g["materials"]:
        pbr=m["pbrMetallicRoughness"]
        maps[m["name"]]={field:pixels(t) for field,t in (
            ("base",pbr["baseColorTexture"]["index"]),("rough",pbr["metallicRoughnessTexture"]["index"]),
            ("normal",m["normalTexture"]["index"]))}
    return meshes,{n["name"]:node(n) for n in g["nodes"]},pcounts,maps
a,x,pa,am=read(prior)
b,y,pb,bm=read(new)
assert a.keys()==b.keys() and x==y
for k in a:
    assert a[k]["position_triangles"]==b[k]["position_triangles"],(k,"vertex position or winding changed")
    assert a[k]["normal_triangles"]==b[k]["normal_triangles"],(k,"physical normals changed")
assert am["Original_Exposed_Ceramic"]==bm["Original_Exposed_Ceramic"] and am["Original_Clinging_Mortar"]==bm["Original_Clinging_Mortar"]
assert all(d==[512,384] for d in bm["Bricks085_Fired_Exterior"].values())
assert all(d==[512,512] for d in bm["Original_Press_Bed_R3"].values())
rec={"pass":True,"r2_glb_sha256":hashlib.sha256(prior.read_bytes()).hexdigest(),
    "r3_glb_sha256":hashlib.sha256(new.read_bytes()).hexdigest(),
    "every_native_position_triangle_winding_and_shading_normal_exact":True,
    "old_new_primitive_count":[pa,pb],"same_scene_node_transforms":x==y,
    "art_triangles":{name:len(m["position_triangles"]) for name,m in b.items()},
    "r2_r3_glb_bytes":[prior.stat().st_size,new.stat().st_size],"detached_embedded_map_size_px":bm}
(ROOT/"proof"/"native_geometry_identity.json").write_text(json.dumps(rec,indent=2)+"\n")
print("R3 canonical physical native geometry unchanged; compact atlas bytes",rec["r2_r3_glb_bytes"])
