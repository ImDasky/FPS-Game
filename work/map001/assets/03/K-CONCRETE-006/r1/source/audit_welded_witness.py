from pathlib import Path
import json,numpy as np
from collections import Counter
r=Path(__file__).resolve().parents[1];P=r/'production';E=r/'evidence'
def parse(f):
 v=[];t=[]
 for line in f.read_text().splitlines():
  if line.startswith('v '):v.append(list(map(float,line.split()[1:])))
  elif line.startswith('f '):t.append([int(x.split('/')[0])-1 for x in line.split()[1:]])
 return np.asarray(v),np.asarray(t)
proof=[]
for k in range(2):
 for tier in ['Near','Far']:
  v1,f1=parse(P/f'SM_Bexley_CastFace_{k}_{tier}.obj');v2,f2=parse(P/f'SM_Bexley_CastReturn_{k}.obj');v=np.vstack([v1,v2]);f=np.vstack([f1,f2+len(v1)]);weld,idx=np.unique(np.rint(v*1.e8).astype('int64'),axis=0,return_inverse=True);tri=idx[f];counts=Counter();orientation=Counter()
  for a,b,c in tri:
   for i,j in [(a,b),(b,c),(c,a)]:
    counts[tuple(sorted([int(i),int(j)]))]+=1;orientation[tuple(sorted([int(i),int(j)]))]+=1 if i<j else -1
  vol=float(np.sum(np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])))/6)
  q={'panel':k,'tier':tier,'vertices_welded':len(weld),'triangles':len(f),'boundary_edges':sum(i==1 for i in counts.values()),'nonmanifold_edges':sum(i>2 for i in counts.values()),'inconsistent_directed_edge':sum(i!=0 for i in orientation.values()),'signed_mesh_volume_m3':vol};proof.append(q);assert q['boundary_edges']==q['nonmanifold_edges']==q['inconsistent_directed_edge']==0 and vol>0,q
(E/'actual-welded-face-and-return-topology.json').write_text(json.dumps(proof,indent=2)+'\n');print(proof)
