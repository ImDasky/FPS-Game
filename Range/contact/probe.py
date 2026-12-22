"""Measured receiving tests. Work on a reopened file in RAM. Do not overwrite the master."""
import bpy,numpy as np,json
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent;s=bpy.context.scene;res={}
assert len(bpy.data.scenes)==1 and not bpy.data.libraries
assert all(im.packed_file for im in bpy.data.images if im.source=='FILE' and im.type=='IMAGE')
for kind in ['cast','plank','rut']:
 m=next(o for o in bpy.data.objects if o.get('source')==kind).data
 h=np.fromfile(P/'data'/kind/'mesh.f32','<f4',offset=8)
 xyz=np.empty(len(m.vertices)*3,dtype='f');m.vertices.foreach_get('co',xyz)
 dev=float(abs(h+1000*xyz[1::3]).max())
 def check(v):
  return (float(np.percentile(v,95)-np.percentile(v,5))>1 and float(np.std(v))>1)
 assert dev<.001 and check(h) and not check(h*0)
 res[kind]=dict(faces=len(m.polygons),max_readback_error_mm=dev,section_p05_to_p95_mm=round(float(np.percentile(h,95)-np.percentile(h,5)),2))
screen=s.objects['Relay / Low screen']
cases={}
for stage,u in [('right',1.47),('left',-1.47),('obstruction',0)]:
 screen.location.x=u;bpy.context.view_layer.update()
 g=bpy.context.evaluated_depsgraph_get()
 def first(a,b):
  d=Vector(b)-Vector(a)
  hit,p,n,k,o,_=s.ray_cast(g,a,d.normalized(),distance=d.length)
  return [o.name,[round(t,4) for t in p]] if hit else None
 routes=[]
 for x in (-.60,-.4,-.2,0,.2,.4,.6):
  for z in (.15,.48,.85,1.02,1.63,1.95):
   a=(x,-9,z);b=(x,3.1,z)
   routes.extend([first(a,b),first(b,a)])
 def scope(x,z):return first((x,-6.4,z),(0,.7,z))
 views={str(x):[scope(x,z) for z in [1.02,1.63]] for x in [-1.46,1.46]}
 cases[stage]=dict(tested=len(routes),blocked=sum(bool(h) for h in routes),first=next((h for h in routes if h),None),views=views)
 print(stage,cases[stage],flush=True)
res['placement']=cases
(P/'proof.json').write_text(json.dumps(res,indent=2))
for side,u in [('right',1.46),('left',-1.46)]:
 v=cases[side]
 assert v['blocked']==0 and v['views'][str(u)][0] and not v['views'][str(u)][1] and not any(v['views'][str(-u)])
assert cases['obstruction']['blocked']>0
print('PASS',res)
