import bpy,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from stock_helpers import connected,box_mm
from mathutils import Vector
src=Path(bpy.data.filepath)
c=bpy.data.collections["05 Facade • Tie-hole concrete"]
out=[]
for ob in c.objects:
    if ob.type != "MESH":continue
    info=[]
    for ix in connected(ob.data):
        dim=box_mm([ob.matrix_world@ob.data.vertices[i].co for i in ix])
        (lx,ly,lz),(hx,hy,hz)=dim
        if hx<4200 or lx>4440 or ly>80 or hy< -350 or lz>2450 or hz<1380:continue
        info.append(dim)
    if info:out.append([ob.name,[m.name for m in ob.data.materials],[[m.type,getattr(m,"width",None)] for m in ob.modifiers],info])
print("G75 STOCK REGISTRY "+json.dumps(out,indent=2),flush=True)
