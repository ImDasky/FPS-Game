"""Supplement the v7 contract with targeted probes of newly built geometry."""
import bpy,sys,json,math,hashlib
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parent
s=bpy.context.scene;dep=bpy.context.evaluated_depsgraph_get()
results={}
def first(p,d,l):
 hit,q,no,i,o,_=s.ray_cast(dep,Vector(p)*.001,Vector(d).normalized(),distance=l*.001)
 return [o.name,round((q*1000-Vector(p)).length,3)] if hit else ['miss',None]
def measure(obj):
 o=obj.evaluated_get(dep)
 v=[o.matrix_world@Vector(a)*1000 for a in o.bound_box]
 return [[round(min(a),4),round(max(a),4)] for a in zip(*v)]
def gate(data,a,b):
 return all(v[0][0]>=a-.002 and v[0][1]<=b+.002 for v in data)
for n in ('F03','F04','F05','S03','S04','S05'):
 parts=[o for o in s.objects if o.name.startswith('Mill / Case '+n)]
 bounds=[measure(o) for o in parts]
 a,b=(6095,6945) if n[0]=='F' else (10334,10708)
 results[n]=dict(parts=len(parts),x=[min(r[0][0] for r in bounds),max(r[0][1] for r in bounds)],envelope=[a,b],within=gate(bounds,a,b),reject_protrusion=not gate(bounds+[[[a-1,b]]],a,b))
for j,x in enumerate([4735,7265,9335,11065]):
 o=next(o for o in s.objects if o.name.startswith('Impact tube') and o.get('sheet_mapping')=='post'+str(j))
 attr=o.data.attributes['Contact']
 v=min(range(len(attr.data)),key=lambda i:attr.data[i].vector.length)
 p=o.matrix_world@o.data.vertices[v].co*1000
 a=math.atan2(p.y+328,p.x-x)
 def difference(t):return abs((a-t+math.pi)%math.tau-math.pi)
 results['tube '+str(j)]=dict(closest_vertex_mm=[round(k,2) for k in p],radius_mm=round(math.hypot(p.y+328,p.x-x),3),angle_error_deg=round(math.degrees(difference(3.9+j*.49)),3),z_error_mm=round(abs(p.z-548-14*j),3),reject_reversed=difference(3.9+j*.49+math.pi)>3)
for x in (338,7440,11460):
 p=Vector((x,-231,44));u=(Vector((x,-94,118))-p).normalized()
 results['outlet '+str(x)]=dict(center=first(p-u*16,u,230),lip=first(p-u*16+Vector((46,0,0)),u,230))
for x in (1820,4600,7380,10160):
 results['clerestory '+str(x)]=dict(pocket=measure(s.objects['Upper shadow pocket'+('' if x==1820 else '.00'+str((x-1820)//2780))])[1][0]-1255,backing=measure(s.objects['Monitor'])[1][0]-1255)
for x in (1042,1766,8402,9126):
 rays=[first((x+rad*math.cos(i*math.tau/48),3460+rad*math.sin(i*math.tau/48),5500),(0,0,-1),320) for rad in (87,122,163,174,218,249) for i in range(48)]
 from collections import Counter
 print(x,Counter((k,round(v,-1)) for k,v in rays if v))
 # Use the actual housing and blade surfaces. The modelled black deck is 239 mm below this origin.
 results['fan '+str(x)]=dict(guard=sum(n.startswith('Mill / Air handler') and 140<v<165 for n,v in rays),blade=sum(n.startswith('Mill / Air handler') and 175<v<230 for n,v in rays),housing=sum(n.startswith('Housing.') and abs(v-239)<.1 for n,v in rays))
for x in (5553,9973):
 results['exit '+str(x)]=first((x,4800,1580),(0,-1,0),27000)
with open(bpy.data.filepath,'rb') as f:results['source']=hashlib.file_digest(f,'sha256').hexdigest()
(P/'records/fit.json').write_text(json.dumps(results,indent=1))
for k,v in results.items():print(k,v)
for k,v in results.items():
 if k[0] in ('F','S'):assert v['parts'] and v['within'] and v['reject_protrusion'],k
 if k.startswith('tube'):assert v['radius_mm']<69 and v['z_error_mm']<18 and v['angle_error_deg']<5 and v['reject_reversed'],k
 if k.startswith('outlet'):assert v['center'][1]>v['lip'][1]+75 and v['lip'][1]<20,k
 if k.startswith('clerestory'):assert v['pocket']>680 and v['backing']>735,k
 if k.startswith('fan'):assert min(v.values())>0 and sum(v.values())==288,k
 if k.startswith('exit'):assert v[0].startswith('Mill / Transfer') and v[1]>19000,k
