"""Actual decoded native source triangles (world transforms, actual visible tier).
Ray tests complement separate original native collision-proxy receipt, not real
building construction or structural validation. No native body alteration."""
from pathlib import Path
import json,sys,numpy as np,hashlib
d,q=map(lambda p:Path(p).resolve(),sys.argv[1:3]);j=json.loads((d/'native-geometry-manifest.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
arrays={};groups={}
def body(obj,id):
 v=np.fromfile(d/(id+'.xyz'),'<f4').reshape(-1,3).astype(float);t=np.fromfile(d/(id+'.idx'),'<i4').reshape(-1,3)
 basis=np.array(obj['world'][:3]).T;orig=np.asarray(obj['world'][3]);vv=v@basis.T+orig
 return vv,t
def get(path,skip=()):
 out=[];verts=[]
 for obj in j['objects']:
  p=obj['path']
  if p.startswith(path+'/')and 'EyeAcross'in obj['selected_views']and not any(p.startswith(x+'/')for x in skip):
   for id,m in obj['parts']:
    v,ix=body(obj,id);out.append(v[ix]);verts.append(v)
 assert out,path
 return np.concatenate(out),np.concatenate(verts)
def ray(t,p,dd,length=.65):
 # Two-sided Moller-Trumbore intersection of actual emitted source triangles.
 p=np.array(p,float);dd=np.array(dd,float);v0=t[:,0];e1=t[:,1]-v0;e2=t[:,2]-v0
 h=np.cross(dd,e2);det=np.einsum('ij,ij->i',e1,h);valid=np.abs(det)>1e-12
 inv=np.zeros_like(det);inv[valid]=1/det[valid]
 ss=p-v0;u=inv*np.einsum('ij,ij->i',ss,h);qq=np.cross(ss,e1);v=inv*(qq@dd);l=inv*np.einsum('ij,ij->i',e2,qq)
 ok=valid&(u>=-1e-7)&(v>=-1e-7)&(u+v<=1.0000001)&(l>=-1e-7)&(l<=length)
 if not np.any(ok):return None
 return p+dd*float(l[ok].min())
street,_=get('Street');rows=[];fails=[]
# Actual physically authored wall toes at the chosen native positive ray
# heights and same ground receiver; virtual 25mm raised source negative.
for name,z0 in [('RidgemereSouth',-8),('WicklowEntry',-4),('RidgemereNorth',0)]:
 root='Context/'+name;t,v=get(root,[root+'/Seal',root+'/Lamp'])
 for x in [.25,.5,3.5,3.75]:
  z=z0+x;p=ray(t,[1.75,.112,z],[1,0,0])
  grd=ray(street,[1.999,.5,z],[0,-1,0],.6)
  bad=ray(t+[0,.025,0],[1.75,.112,z],[1,0,0])
  ok=p is not None and grd is not None and bad is None and abs(p[0]-2.)<=.015 and abs(grd[1]-.1)<.002
  h={'bay':name,'station_world_z':z,'actual_source_wall_toe_x_m':None if p is None else p[0],'actual_source_grade_y_m':None if grd is None else grd[1],'actual_source_grade_to_original_toe_bottom_gap_mm':None if grd is None else (.1-grd[1])*1000,'raised_source_gap_negative':bad is None,'pass':bool(ok)}
  rows.append(h)
  if not ok:fails.append(h)
# Real source contacts sampled from exact mesh bottom/rear points; all native
# proxy tests separately verified by integration agent, no false equivalence.
props=[]
for name in ['Marker','Bin']:
 t,verts=get('Context/'+name);base=verts[:,1].min()
 candidates=np.unique(verts[verts[:,1]<=base+.0004],axis=0)
 # Use actual corners and centering across all real lowest boundary source vertices.
 chosen=[]
 for i in [0,2]:
  for f in [np.argmin,np.argmax]:chosen.append(candidates[f(candidates[:,i])])
 values=[]
 for v in chosen:
  g=ray(street,[v[0],.5,v[2]],[0,-1,0],.6)
  gap=None if g is None else (v[1]-g[1])*1000
  ok=g is not None and abs(gap)<2.5
  values.append({'actual_bottom_point':v.tolist(),'actual_source_grade_gap_mm':gap,'raised_25mm_visual_negative_gap_mm':None if gap is None else gap+25,'pass':bool(ok)})
  if not ok:fails.append({'prop':name,'actual_source_bottom':values[-1]})
 props.append({'prop':name,'actual_source_bottom_y_m':float(base),'source_samples':values})
wall,_=get('Context/WicklowEntry',['Context/WicklowEntry/Seal','Context/WicklowEntry/Lamp'])
for name in ['Seal','Lamp']:
 t,verts=get('Context/WicklowEntry/'+name);rear=verts[:,0].max();candidates=np.unique(verts[verts[:,0]>=rear-.0004],axis=0)
 chosen=[]
 for i in [1,2]:
  for f in [np.argmin,np.argmax]:chosen.append(candidates[f(candidates[:,i])])
 values=[]
 for v in chosen:
  g=ray(wall,[1.6,v[1],v[2]],[1,0,0],.9)
  gap=None if g is None else (g[0]-v[0])*1000
  ok=g is not None and abs(gap)<3
  values.append({'actual_rear_point':v.tolist(),'actual_visual_rear_to_wall_gap_mm':gap,'withdrawn_25mm_visual_negative_gap_mm':None if gap is None else gap+25,'pass':bool(ok)})
  if not ok:fails.append({'prop':name,'actual_source_rear':values[-1]})
 props.append({'prop':name,'actual_source_rear_x_m':float(rear),'source_samples':values})
report={'scope':'Existing actual decoded native mesh triangles for EyeAcross selected LOD, independent from collision proxy; exact actual geometry and transforms, actual source toe and prop contacts plus virtual displacement negatives. Facade-to-footway visible datum only, no back foundation or structural claim.','native_geometry_manifest_sha256':sha(d/'native-geometry-manifest.json'),'actual_wall_toe_checks':rows,'actual_prop_source_checks':props,'checks':len(rows)+sum(len(p['source_samples'])for p in props),'failures':fails,'status':'PASS'if not fails else'HOLD'}
(q/'evidence/actual-visible-source-contact-probe.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2));sys.exit(1 if fails else 0)
