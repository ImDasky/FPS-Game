"""Measure topology and exact rebuild on original saved OBJs. Verify the extra inspection camera does not alter any previous camera/material/mesh/placement data."""
from pathlib import Path
import json,hashlib,sys
import numpy as np
D=Path(__file__).resolve().parents[1];reg,old,new=map(Path,sys.argv[1:4]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();j=json.loads((D/'native/geometry.json').read_text());rows={};bad=[]
for name,r in j['roles'].items():
 p=D/'native'/r['name'];v=[];u=[];f=[];ft=[]
 for l in p.read_text().splitlines():
  s=l.split()
  if not s:continue
  if s[0]=='v':v.append(list(map(float,s[1:])))
  elif s[0]=='vt':u.append(list(map(float,s[1:])))
  elif s[0]=='f':
   ix=[list(map(int,t.split('/')))for t in s[1:]]
   f.append([n[0]-1 for n in ix]);ft.append([n[1]-1 for n in ix])
 v=np.array(v);u=np.array(u);f=np.array(f);ft=np.array(ft);a=v[f];b=u[ft];areas=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1)/2;uvcross=np.abs(np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]))
 ed=np.vstack((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]));keys=np.sort(ed,axis=1);_,inv,cnt=np.unique(keys,axis=0,return_counts=True,return_inverse=True);edge_balance=np.bincount(inv,weights=np.where(ed[:,0]<ed[:,1],1,-1))
 good={'exact_regeneration':sha(p)==r['sha256']==sha(reg/p.name),'positive_closed_volume':float(np.einsum('ij,ij->i',a[:,0],np.cross(a[:,1],a[:,2])).sum()/6)>0,'all_edges_incidence_two':bool((cnt==2).all()),'all_edges_orientation_balanced':bool((edge_balance==0).all()),'finite':bool(np.isfinite(v).all() and np.isfinite(u).all()),'all_faces_nondegenerate':bool((areas>1e-12).all()),'all_uv_faces_nondegenerate':bool((uvcross>1e-14).all())}
 bad.extend(name+':'+k for k,b in good.items()if not b);rows[name]={'checks':good,'triangles':len(f),'vertices':len(v),'minimum_source_area_m2':float(areas.min()),'sha256':sha(p)}
a=json.loads((old/'native-geometry-manifest.json').read_text());b=json.loads((new/'native-geometry-manifest.json').read_text());camunchanged=all(v==b['cameras'][k] for k,v in a['cameras'].items())
eq={p.name:sha(p)for p in old.glob('native_*')if p.is_file()and sha(p)==sha(new/p.name)};count=len(list(old.glob('native_*')))
if not (count==len(eq) and camunchanged and set(b['cameras'])-set(a['cameras'])=={'TrueLip'} and all(a.get(k)==b.get(k)for k in ['objects','meshes','materials','eye_at_m'])):bad.append('unchanged native artwork buffer or old camera mismatch')
r={'asset':'Kirkstead','source_topology':rows,'source_dimensions_identical':sha(reg/'geometry.json')==sha(D/'native/geometry.json'),'actual_native_arrays_identical_after_camera_addition':eq,'old_cameras_identical':camunchanged,'camera_addition':'TrueLip only','active_native_source_buffer_count':count,'failures':bad}
(D/'checks/rebuild-native-transfer.json').write_text(json.dumps(r,indent=1)+'\n');print('source',len(rows),'native unchanged buffers',len(eq),'failures',bad);assert not bad and r['source_dimensions_identical']
