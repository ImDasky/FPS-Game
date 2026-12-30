"""Independently register each actual original fine fiber source component and triangle interior from actual saved OBJ, not authored analytic geometry. Native imported actual triangle direct check separate."""
from pathlib import Path
import json,numpy as np
p=Path(__file__).resolve().parents[1];s=json.load(open(p/'proof/source-geometry.json'));out={}
for k in ('Near','Far'):
 f=p/'production/meshes'/f'SM_URB_Ternwick_{k}.obj';V=[];F=[]
 for l in f.read_text().splitlines():
  if l.startswith('v '):V.append([float(x)*1000 for x in l.split()[1:]])
  if l.startswith('f '):F.append([int(x.split('/')[0])-1 for x in l.split()[1:]])
 V=np.array(V);F=np.array(F);parent=list(range(len(V)))
 def find(x):
  while x!=parent[x]:parent[x]=parent[parent[x]];x=parent[x]
  return x
 for a,b,c in F:parent[find(b)]=find(a);parent[find(c)]=find(a)
 groups={}
 for i,f in enumerate(F):groups.setdefault(find(f[0]),[]).append(i)
 g=sorted(groups.values(),key=lambda x:min(F[x[0]]));assert len(g)==s[k]['fiber_count']+1
 rows=[]
 for i,idx in enumerate(g[1:]):
  md=s[k]['fibers'][i];root=np.array(md['root_mm']);tip=np.array(md['tip_mm']);direction=(tip-root);L=np.linalg.norm(direction);direction/=L
  tri=V[F[idx]];ctr=tri.mean(axis=1);cross=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);areas=np.linalg.norm(cross,axis=1)
  middle=(ctr-root)@direction;valid=np.where((middle>.32*L)&(middle<.84*L))[0];assert len(valid)>0
  z=valid[np.argmax(areas[valid])];a=tri[z];center=a.mean(axis=0);normal=cross[z]/areas[z]
  rows.append({'fiber':i,'source_triangle_index':idx[z],'corners_mm':a.tolist(),'center_mm':center.tolist(),'normal':normal.tolist(),'source_area_mm2':float(areas[z]/2),'source_interior_segment_from_mm':(center+normal*.050).tolist(),'source_interior_segment_to_mm':(center-normal*.028).tolist()})
 out[k]=rows;print(k,len(rows),flush=True)
(p/'proof/registered-fray-interior.json').write_text(json.dumps({'tiers':out,'scope':'Actual saved source OBJ individually anchored fine fiber exact corners and non-grazing actual center ray, native imported corresponding triangle direct check; separate nearest tiny grazing diagnostic not physical collision.'},indent=2)+'\n')
