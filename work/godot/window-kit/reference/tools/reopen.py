"""Fresh readback of the detached game-only pieces; no connected scene needed."""
import bmesh,bpy,hashlib,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
lib=root/"evidence/G75-window-only.blend"
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
sha=digest(lib)
expected=json.loads((root/"evidence/native-section-proof.json").read_text())["replacement"]["blend_sha256"]
assert sha==expected
with bpy.data.libraries.load(str(lib),link=False) as (src,dst):
    assert not src.scenes and len(src.objects)==3
    dst.objects=list(src.objects)
out={}
for o in dst.objects:
    assert o and o.type=="MESH" and not o.modifiers and o.rigid_body is None
    assert len(o.data.materials)==1 and o.data.materials[0].name=="Forge / Graphite"
    m=o.data
    verts=[tuple(v.co) for v in m.vertices]
    b=[[round(1000*f(q[i] for q in verts),4) for i in range(3)] for f in (min,max)]
    bm=bmesh.new();bm.from_mesh(m);assert all(x.is_manifold for x in bm.edges);vol=bm.calc_volume(signed=True);bm.free();assert vol>0
    assert all(allowed0-.003<=actual0<=actual1<=allowed1+.003 for allowed0,allowed1,actual0,actual1 in zip([4281,-257,1380],[4379,119,2416],b[0],b[1]))
    out[o.name]={"bounds_mm":b,"faces":len(m.polygons),"signed_vol_m3":vol,
                 "material":o.data.materials[0].name,"no_physics":True,"modifier_count":0}
assert digest(lib)==sha
print("G75_DETACHED_READBACK="+json.dumps({"sha256":sha,"objects":out},sort_keys=True),flush=True)
