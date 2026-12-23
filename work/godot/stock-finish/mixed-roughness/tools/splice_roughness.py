"""Exact G26 GLB except for replacing its roughness PNG with the verified native G49 1K bake."""
import copy
import hashlib
from io import BytesIO
import json
from pathlib import Path
import struct
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
RAW_2K="62a209344756bc718aa031651e555553c255c849584a8e13efb310b78e9e3651"
RAW_1K="f27dfdc36d4cf63958b1bb19c7d1bad9286e6bc49323c4d1882b0ebd86c23e8e"
PIN_SOURCE="4744651b2e198ac81400397f34c4008f8a046754f32261aa839246c7261f805e"
EXPECTED_MAP_HASHES={
  "basecolor":"0b8a88262946861f6172d3c9f43c752bb08a6aa12b652ddcf94b306d1bcfe1d2",
  "normal":"dd87f3ef147492794e8cc64d2ae56a851e699a1eed40a0de2609eb5aca63277d",
}
PIN_MAT="Relay05_Stock_Cast_ProceduralBake"
def sha(b):return hashlib.sha256(b).hexdigest()
def unpack(b):
    assert struct.unpack_from("<4sII",b,0)==(b"glTF",2,len(b))
    n,j=struct.unpack_from("<I4s",b,12)
    assert j==b"JSON"
    m,tag=struct.unpack_from("<I4s",b,20+n)
    assert tag==b"BIN\0" and len(b)==20+n+8+m
    return json.loads(b[20:20+n]),b[28+n:]

def image_loc(doc,kind):
    mat=next(x for x in doc["materials"] if x["name"]==PIN_MAT)
    if kind=="normal": tex=mat["normalTexture"]
    else:
        pbr=mat["pbrMetallicRoughness"]
        tex=pbr["metallicRoughnessTexture" if kind=="roughness" else "baseColorTexture"]
    i=doc["textures"][tex["index"]]["source"]
    view=doc["images"][i]["bufferView"]
    assert doc["images"][i]["mimeType"]=="image/png"
    return i,view

def view_bytes(doc,bin_data,index):
    v=doc["bufferViews"][index]
    assert v.get("buffer",0)==0
    start=v.get("byteOffset",0)
    return bin_data[start:start+v["byteLength"]]

def chunk(pad):
    return pad + b"\0"*((-len(pad))%4)
def bytes_of(doc,bin_data):
    j=json.dumps(doc,separators=(",",":"),ensure_ascii=False).encode()
    j+=b" "*((-len(j))%4)
    b=chunk(bin_data)
    return struct.pack("<4sII",b"glTF",2,28+len(j)+len(b))+struct.pack("<I4s",len(j),b"JSON")+j+struct.pack("<I4s",len(b),b"BIN\0")+b

def main():
    a=(ROOT/"reference"/"visual"/"relay_cast_panel.glb").read_bytes()
    donor=(ROOT/".."/"godot-scene-budget"/"one"/"visual"/"relay_cast_panel.glb").read_bytes()
    assert sha(a)==RAW_2K and sha(donor)==RAW_1K
    src,ddata=unpack(a); other,donor_data=unpack(donor)
    ii,k=image_loc(src,"roughness")
    oi,new_k=image_loc(other,"roughness")
    item=src["bufferViews"][k]
    assert sum(1 for im in src["images"] if im.get("bufferView")==k)==1
    assert all(acc.get("bufferView")!=k for acc in src["accessors"])
    start=item.get("byteOffset",0)
    end=start+len(chunk(view_bytes(src,ddata,k)))
    src_png_count=src["buffers"][0]["byteLength"]
    assert src_png_count <=len(ddata)<=src_png_count+3
    replacement=view_bytes(other,donor_data,new_k)
    for data,square in [(view_bytes(src,ddata,k),2048),(replacement,1024)]:
        im=Image.open(BytesIO(data));assert im.format=="PNG" and im.size==(square,square)
    proposed_data=ddata[:start]+chunk(replacement)+ddata[end:]
    adj=len(chunk(replacement))-(end-start)
    proposal=copy.deepcopy(src)
    for i,v in enumerate(proposal["bufferViews"]):
        if i==k:
            v["byteLength"]=len(replacement)
        elif v.get("byteOffset",0)>=end:
            v["byteOffset"]=v.get("byteOffset",0)+adj
        else:
            assert v.get("byteOffset",0)+v["byteLength"]<=start
    proposal["buffers"][0]["byteLength"]+=adj
    for k2 in set(src)-{"buffers","bufferViews"}:
        assert proposal[k2]==src[k2]
    final=bytes_of(proposal,proposed_data)
    got,d=unpack(final)
    assert view_bytes(got,d,k)==replacement
    diff=[i for i in range(len(src["bufferViews"])) if view_bytes(src,ddata,i)!=view_bytes(got,d,i)]
    assert diff==[k],diff
    maps={}
    for arm in ("reference","mixed"):
        flat=ROOT/arm/"visual"/"maps"
        current={q:sha((flat/(q+".png")).read_bytes()) for q in ("basecolor","normal","roughness")}
        for name,h in EXPECTED_MAP_HASHES.items():assert current[name]==h
        maps[arm]=current
    path=ROOT/"mixed"/"visual"/"relay_cast_panel.glb";path.write_bytes(final)
    embedded={}
    for kind in ("basecolor","normal","roughness"):
        _,at=image_loc(src,kind);_,gt=image_loc(got,kind)
        a1=view_bytes(src,ddata,at);a2=view_bytes(got,d,gt)
        embedded[kind]={"reference_sha256":sha(a1),"mixed_sha256":sha(a2),"byte_exact":a1==a2,
            "reference_embedded_bytes":len(a1),"mixed_embedded_bytes":len(a2)}
    assert embedded["basecolor"]["byte_exact"] and embedded["normal"]["byte_exact"] and not embedded["roughness"]["byte_exact"]
    result={"source_blender_sha256":PIN_SOURCE,"reference_glb_sha256":RAW_2K,"one_k_donor_glb_sha256":RAW_1K,
            "mixed_glb_sha256":sha(final),"changed_buffer_views":diff,"all_unrelated_buffer_views_byte_exact":True,
            "map_png_sha256":maps,"embedded_images":embedded,
            "bytes":{"reference_glb":len(a),"mixed_glb":len(final),"saved":len(a)-len(final),
              "pct_saved":100.0*(1.-len(final)/len(a))}}
    (ROOT/"evidence"/"mixed-receipt.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))
if __name__=="__main__":main()
