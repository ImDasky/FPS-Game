"""Independent ray/segment check on the actual exported OBJ triangles. Verifies hollow-looking inert visual geometry is not a painted cap, using true annular mesh intersections. This is purely a fictional computer-game visual prop, not a real equipment specification."""
from pathlib import Path
import json,numpy as np,math
P=Path(__file__).resolve().parents[1]
def reader(f):
 v=[];idx=[]
 for l in f.read_text().splitlines():
  if l.startswith('v '):v.append([float(x)for x in l.split()[1:]])
  if l.startswith('f '):idx.append([int(x.split('/')[0])-1 for x in l.split()[1:]])
 return np.array(v),np.array(idx)
def hits(tri,a,b):
 unit=b-a;d=np.linalg.norm(unit);unit/=d;edge1=tri[:,1]-tri[:,0];edge2=tri[:,2]-tri[:,0];p=np.cross(unit,edge2);det=(p*edge1).sum(1);valid=np.abs(det)>1e-15;inv=np.divide(1.,det,out=np.zeros_like(det),where=valid);tvec=a-tri[:,0];u=(tvec*p).sum(1)*inv;q=np.cross(tvec,edge1);v=(q*unit).sum(1)*inv;t=(edge2*q).sum(1)*inv
 return t[valid & (u>=-1e-7)&(v>=-1e-7)&(u+v<=1.0000001)&(t>=0)&(t<=d)]
results={};fails=[]
for tier,n,m in [('Near',160,20),('Far',80,12)]:
 v,f=reader(P/'production/meshes'/f'SM_URB_Ormsgate_{tier}.obj');tri=v[f];offset=(n+1)*m;roles={}
 for j,k0,name in [(0,1,'begin'),(n,n-1,'end')]:
  outer=v[j*m:j*m+m];inner=v[offset+j*m:offset+j*m+m];center=inner.mean(0);inside=v[offset+k0*m:offset+k0*m+m].mean(0);direction=inside-center;direction/=np.linalg.norm(direction)
  clear=[];ring=[]
  for factor in [0,.21,.42]:
   for k in (0,m//4,m//2,3*m//4):
    pt=center+factor*(inner[k]-center);r=hits(tri,pt-direction*.0035,pt+direction*.0035);clear.append(len(r))
  # Interpolated actual annular face interiors, not vertices or fabricated silhouettes.
  for k in range(m):
   z=(k+1)%m;pt=.28*outer[k]+.37*inner[k]+.35*inner[z];r=hits(tri,pt-direction*.0035,pt+direction*.0035);ring.append(len(r))
  passed=not any(clear) and min(ring)>=1
  if not passed:fails.append((tier,name))
  roles[name]={'clear_axial_ray_hit_counts':clear,'annular_material_interior_ray_hit_counts':ring,'clear_tests':len(clear),'wall_tests':len(ring),'passes':passed}
 results[tier]=roles
report={'scope':'Exact authored OBJ triangle intersections across both apertures and material ring. Visual computer asset only.','failures':fails,'tier_end_apertures':results};(P/'proof/actual-open-bore-proof.json').write_text(json.dumps(report,indent=2)+'\n');print([(t,n,k['clear_tests'],k['wall_tests'],k['passes'])for t,r in results.items()for n,k in r.items()]);assert not fails,fails
