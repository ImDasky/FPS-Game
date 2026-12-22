import bpy,json
from mathutils import Vector
s=bpy.context.scene;bpy.context.view_layer.update()
g=bpy.context.evaluated_depsgraph_get()
lo=Vector((-1.15,-9.55,-.025));hi=Vector((1.15,3.65,2.15))
rows=[];kinds={};roots={}
for i in g.object_instances:
 o=i.object;k=o.type;kinds[k]=kinds.get(k,0)+1
 if i.is_instance and i.parent:
  n=i.parent.name
  roots[n]=roots.get(n,0)+1
 if k not in ('MESH','FONT','SURFACE','CURVE','META') or not i.show_self:continue
 w=i.matrix_world
 ps=[w@Vector(pt) for pt in o.bound_box]
 ext=[(min(v[j] for v in ps),max(v[j] for v in ps)) for j in range(3)]
 if all(lo[j]<=b and hi[j]>=a for j,(a,b) in enumerate(ext)):rows.append((i.parent.name if i.is_instance and i.parent else '-',o.name,k,ext,len(o.data.polygons) if k=='MESH' else None))
for row in rows: print(json.dumps(row))
print('kinds',kinds,len(rows))
def cast(x,y):
 ret=s.ray_cast(g,(x,y,2.0),(0,0,-1),distance=3)
 if ret[0]: return (round(ret[1].z,5),ret[4].name)
 return None
for x in [-1.02,-.90,-.60,-.42,-.3,0,.3,.42,.60,.90,1.02]:
 print('FLOOR',x,[(round(j/4,2),cast(x,j/4)) for j in range(-36,13)])
