"""Independent on-disk topology + UV check of the actual imported runtime meshes, not the authoring arrays."""
from pathlib import Path
from collections import defaultdict, Counter
import json,sys
import numpy as np
d=Path(sys.argv[1]);out={};fault=[]
for f in d.glob('*.readback.json'):
 if not f.name.startswith(('Near-','Far-')):continue
 a=json.loads(f.read_text());v=np.array(a['p']);n=np.array(a['n']);uv=np.array(a['uv']);ind=np.array(a['idx']).reshape(-1,3)
 # Split attribute seams, group exact source grid within 3/10 micrometre (well under authoring precision).
 _,inv=np.unique(np.rint(v*3e6).astype(int),axis=0,return_inverse=True);tri=inv[ind];edges=defaultdict(list)
 for k,tt in enumerate(tri):
  for ia,ib in zip(tt,np.roll(tt,-1)):
   e=(min(int(ia),int(ib)),max(int(ia),int(ib)));edges[e].append((k,1 if ia<ib else -1))
 parent=np.arange(len(tri));defx=lambda i:i
 def get(j):
  while parent[j]!=j:parent[j]=parent[parent[j]];j=parent[j]
  return j
 for vv in edges.values():
  if len(vv)==2:
   i,j=(z[0] for z in vv);parent[get(j)]=get(i)
 groups=defaultdict(list)
 for k in range(len(tri)):groups[get(k)].append(k)
 vols=[]
 for fidx in groups.values():
  tr=v[ind[fidx]];org=tr.reshape(-1,3).mean(0);tr=tr-org
  # Godot clockwise. Negative mathematical signed volume => outward mesh.
  vols.append(float(-np.einsum('ij,ij->i',tr[:,0],np.cross(tr[:,1],tr[:,2])).sum()/6))
 ea=Counter(map(len,edges.values()));bad=sum(len(vv)==2 and vv[0][1]==vv[1][1] for vv in edges.values());triwr=sum(t<=0 for t in vols)
 tr=v[ind];uv=uv[ind];ex=tr[:,1]-tr[:,0];ey=tr[:,2]-tr[:,0];su=uv[:,1]-uv[:,0];sv=uv[:,2]-uv[:,0];area=np.linalg.norm(np.cross(ex,ey),axis=1);a_uv=np.abs(su[:,0]*sv[:,1]-su[:,1]*sv[:,0]);scale=np.sqrt(area/a_uv)
 out[f.name]={'closed_components':len(vols),'min_volume_m3':min(vols),'nonpositive_components':triwr,'edge_multiplicities':dict(sorted(ea.items())),'same_direction_paired_edges':int(bad),'metric_metres_per_tile_quantiles_01_50_99':np.round(np.quantile(scale,[.01,.5,.99]),4).tolist(),'source_tris':len(tri),'area_m2':float(area.sum()/2)}
 if set(ea)!={2} or bad or triwr:fault.append(f.name)
r={'scope':'Actual returned Godot render arrays; weld attribute seams, oriented closed component checks in local double precision; actual sampled UV area. No target pixel or performance claim.','meshes':out,'failed':fault,'pass':not fault}
(d/'native-solids-metric.json').write_text(json.dumps(r,indent=2)+'\n');print('CORNER_SOLIDS',not fault,[(k,z['closed_components'],z['edge_multiplicities'],z['same_direction_paired_edges']) for k,z in out.items()]);sys.exit(1 if fault else 0)
