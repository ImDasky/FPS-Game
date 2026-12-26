from pathlib import Path
import numpy as np,json
from collections import Counter
P=Path(__file__).resolve().parents[1]
res={}
def read(path):
 p=[];uv=[];parts={};key=None
 for row in path.read_text().splitlines():
  w=row.split()
  if not w:continue
  if w[0]=='v':p.append([float(x) for x in w[1:]])
  if w[0]=='vt':uv.append([float(x) for x in w[1:]])
  if w[0]=='g':key=w[1];parts[key]=[]
  if w[0]=='f':parts[key].append([int(x.split('/')[0])-1 for x in w[1:]])
 return np.array(p),np.array(uv),parts
for file in sorted((P/'production'/'meshes').glob('*.obj')):
 p,uv,parts=read(file); stat=[]
 for n,fs in parts.items():
  f=np.array(fs);P3=p[f];nm=np.cross(P3[:,1]-P3[:,0],P3[:,2]-P3[:,0]);a=np.linalg.norm(nm,axis=1)/2
  origin=np.mean(P3.reshape((-1,3)),axis=0)
  signed=float(np.sum((P3[:,0]-origin)*np.cross(P3[:,1]-origin,P3[:,2]-origin))/6)
  edges=Counter(tuple(sorted((int(x),int(y)))) for face in fs for x,y in zip(face,face[1:]+[face[0]]))
  directed=Counter((int(x),int(y)) for face in fs for x,y in zip(face,face[1:]+[face[0]]))
  stat.append(dict(part=n,triangles=len(f),bad_edge_count=sum(v!=2 for v in edges.values()),bad_winding_pairs=sum(v!=directed[y,x] for (x,y),v in directed.items()),zero_area=int((a<1e-14).sum()),signed_cm3=round(signed*1e6,6)))
 res[file.name]={'parts':stat,'vertices':len(p),'uv_count':len(uv),'bounds_m':[p.min(0).tolist(),p.max(0).tolist()],'finite':bool(np.isfinite(p).all() and np.isfinite(uv).all())}
issues=[(k,s['part'],s['bad_edge_count'],s['bad_winding_pairs'],s['zero_area'],s['signed_cm3']) for k,d in res.items() for s in d['parts'] if s['bad_edge_count'] or s['bad_winding_pairs'] or s['zero_area'] or s['signed_cm3']<=0]
print('QA',issues)
(P/'proof'/'actual-topology.json').write_text(json.dumps({'per_mesh':res,'issues':issues},indent=2)+'\n')
