from pathlib import Path
import json,struct,hashlib,sys,math
import numpy as np
from scipy.spatial import cKDTree
r,foundation=map(Path,sys.argv[1:3]);reg=json.loads((r/'production/Glenwick-physical-register.json').read_text())
def read(p):
 b=p.read_bytes();sz=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+sz]);raw=b[sz+28:]
 def ac(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];d={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];return np.frombuffer(raw,{5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']],a['count']*d,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,d)
 return {n['name']:[({k:ac(i)for k,i in q['attributes'].items()},ac(q['indices']).reshape(-1,3).astype(int))for q in j['meshes'][n['mesh']]['primitives']]for n in j['nodes']}
def tri(parts):return np.concatenate([a['POSITION'][f]for a,f in parts]).astype(float)
def verts(parts):return np.concatenate([a['POSITION']for a,f in parts]).astype(float)
def ray(t,o,d,hi=.5):
 o=np.asarray(o);d=np.asarray(d);e=t[:,1]-t[:,0];f=t[:,2]-t[:,0];p=np.cross(d,f);den=np.sum(e*p,axis=1);m=abs(den)>1.e-11;t,e,f,p,den=t[m],e[m],f[m],p[m],den[m];a=o-t[:,0];q=np.cross(a,e);u=np.sum(a*p,axis=1)/den;v=q@d/den;z=np.sum(f*q,axis=1)/den
 g=(u>=-2e-6)&(v>=-2e-6)&(u+v<=1.000002)&(z>=-1.e-8)&(z<=hi);return np.unique(np.round(z[g],8))
def top(t):
 v=t[:,:,[0,2]];a=v[:,1]-v[:,0];b=v[:,2]-v[:,0];d=a[:,0]*b[:,1]-a[:,1]*b[:,0];g=abs(d)>1e-12;t,v,a,b,d=t[g],v[g],a[g],b[g],d[g]
 def f(p):
  q=np.asarray(p)-v[:,0];u=(q[:,0]*b[:,1]-q[:,1]*b[:,0])/d;w=(a[:,0]*q[:,1]-a[:,1]*q[:,0])/d;m=(u>=-1.e-6)&(w>=-1.e-6)&(u+w<=1.000001)
  y=t[:,0,1]+(t[:,1,1]-t[:,0,1])*u+(t[:,2,1]-t[:,0,1])*w;return float(max(y[m]))if m.any()else None
 return f
def shapes(p):
 m=read(p);return {name.split('.')[0]:parts for name,parts in m.items()}
def actual_top(t,point):return top(t)(point)
def up(t,x,z,lo=-.1):
 hit=ray(t,(x,lo,z),(0,1,0),.4);return None if len(hit)==0 else lo+float(min(hit))
def down(t,x,z,hi=.30):
 hit=ray(t,(x,hi,z),(0,-1,0),.4);return None if len(hit)==0 else hi-float(min(hit))
# The 22 original interior slots were direct-proven in main source gate. Check the four additional visible end apertures separately; preserve original proof unchanged.
results={}
for tier in ['Near','Far']:
 p=r/'production'/('Glenwick-'+tier+'.glb');assert hashlib.sha256(p.read_bytes()).hexdigest()==reg['native_tiers'][tier]['native_glb']['sha256'];m=shapes(p);metal=top(tri(m['GrilleZinc']));host=top(np.concatenate((tri(m['ReceiverCastSlab']),tri(m['ReceiverWalkJoint']))));allsource=top(np.concatenate([tri(x)for x in m.values()]));prior=top(tri(list(read(foundation/('D-SIDEWALK-001-'+tier+'.glb')).values())[0]));refs=[]
 for bank in [0,1]:
  b=[x for x in reg['native_tiers'][tier]['actual_straight_bar_centers']if x['bank']==bank];lo=min(x['center_x']for x in b)-.015;hi=max(x['center_x']for x in b)+.015;z=-b[0]['center_blender_y']
  for x in [((1.1-.541)+lo)*.5,((1.1+.541)+hi)*.5]:
   assert metal((x,z))is None and host((x,z))is None;hit=allsource((x,z));old=prior((x,z));assert hit is not None and abs(hit+.025)<.00002 and old is not None and old>.099;refs.append({'bank':bank,'actual_end_slot_xz_m':[x,z],'actual_visible_floor_y_m':hit,'actual_original_uncut_negative_y_m':old})
 results[tier]=refs
(r/'evidence/actual-additional-four-end-slot-proof.json').write_text(json.dumps({'actual_end_apertures_per_tier':results,'actual_open_apertures_including_previous_22_per_tier':26,'scope':'Independent true actual geometric end slots and real original uncut source negative, no additional new geometry.'},indent=2)+'\n');print('ACTUAL all remaining end slots passed',[(k,len(v))for k,v in results.items()])
