"""Measure original closed source topology, nondegenerate UVs, exact regeneration and true imported native buffer identity. No art or GPU claims."""
from pathlib import Path
import json,hashlib,sys
import numpy as np
D=Path(__file__).resolve().parents[1];reg,old=map(Path,sys.argv[1:3]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();j=json.loads((D/'native/geometry.json').read_text());rows={};bad=[]
for name,r in j['roles'].items():
 p=D/'native'/r['file'];v=[];u=[];f=[];ft=[]
 for l in p.read_text().splitlines():
  s=l.split()
  if not s:continue
  if s[0]=='v':v.append(list(map(float,s[1:])))
  elif s[0]=='vt':u.append(list(map(float,s[1:])))
  elif s[0]=='f':
   ix=[list(map(int,t.split('/')))for t in s[1:]]
   f.append([n[0]-1 for n in ix]);ft.append([n[1]-1 for n in ix])
 v=np.array(v);u=np.array(u);f=np.array(f);ft=np.array(ft);a=v[f];b=u[ft];areas=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1)/2;aa=b[:,1]-b[:,0];bb=b[:,2]-b[:,0];uvcross=np.abs(aa[:,0]*bb[:,1]-aa[:,1]*bb[:,0])
 ed=np.vstack((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]));keys=np.sort(ed,axis=1);_,inv,cnt=np.unique(keys,axis=0,return_counts=True,return_inverse=True);edge_balance=np.bincount(inv,weights=np.where(ed[:,0]<ed[:,1],1,-1))
 good={'exact_regeneration':sha(p)==r['sha256']==sha(reg/p.name),'positive_closed_volume':float(np.einsum('ij,ij->i',a[:,0],np.cross(a[:,1],a[:,2])).sum()/6)>0,'all_edges_incidence_two':bool((cnt==2).all()),'all_edges_orientation_balanced':bool((edge_balance==0).all()),'finite':bool(np.isfinite(v).all() and np.isfinite(u).all()),'all_faces_nondegenerate':bool((areas>1e-12).all()),'all_uv_faces_nondegenerate':bool((uvcross>1e-14).all())}
 bad.extend(name+':'+k for k,b in good.items()if not b);rows[name]={'checks':good,'triangles':len(f),'vertices':len(v),'minimum_source_area_m2':float(areas.min()),'sha256':sha(p)}
r={'asset':'AldwychPaintFilmMaster','source_topology':rows,'exact_regenerated_dimensions':sha(reg/'geometry.json')==sha(D/'native/geometry.json'),'native_loaded_array_sha256':{p.name:sha(p)for p in old.glob('native*') if p.is_file()},'failures':bad}
(D/'checks/source-rebuild-native-array-lock.json').write_text(json.dumps(r,indent=1)+'\n');print('source roles',len(rows),'native buffer files',len(r['native_loaded_array_sha256']),'failures',bad);assert not bad and r['exact_regenerated_dimensions']
