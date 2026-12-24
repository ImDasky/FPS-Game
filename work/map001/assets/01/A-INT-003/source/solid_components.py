"""Native triangles (Godot clockwise), weld by 1µm position and verify volumes/closed topology per disconnected piece, including each channel individually."""
import numpy as np,json,sys
from pathlib import Path
from collections import defaultdict
p=Path(sys.argv[1]);result={}
def find(parent,x):
 while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
 return x
for f in sorted([*p.glob('Near-*.readback.json'),*p.glob('Far-*.readback.json')]):
 d=json.loads(f.read_text());vs=np.array(d['p']);fc=np.array(d['idx']).reshape(-1,3)[:,[0,2,1]];a,b,c=vs[fc].transpose((1,0,2));vol=np.einsum('ij,ij->i',a,np.cross(b,c))/6
 uq,reverse=np.unique(np.rint(vs*1e6).astype('int64'),axis=0,return_inverse=True);corn=reverse[fc];parent=list(range(len(uq)))
 for tri in corn:
  for k in (1,2):
   j,l=find(parent,tri[0]),find(parent,tri[k]);parent[j]=l
 groups=defaultdict(list)
 for i,t in enumerate(corn):groups[find(parent,t[0])].append(i)
 rr=[]
 for ii in groups.values():
  fcs=corn[ii];edges=defaultdict(list)
  for tri in fcs:
   for v,w in zip(tri,np.roll(tri,-1)):edges[tuple(sorted((v,w)))].append(1 if v<w else -1)
  w=sum(1 for e in edges.values() if sorted(e)!=[-1,1]);nfaces=len(ii);verts=len(np.unique(fcs));E=len(edges);chi=verts-E+nfaces
  vv=float(vol[ii].sum());assert w==0 and vv>0 and chi in (0,2),(f,w,vv,chi)
  rr.append({'native_position_vertices':verts,'edges':E,'triangles':nfaces,'Euler_characteristic':chi,'nonreversed_edge_pairs':w,'positive_signed_volume_m3':vv})
 result[f.stem]=rr
(p/'signed-solids.json').write_text(json.dumps(result,indent=2)+'\n');print(sum(map(len,result.values())),'positive independently closed shells')
