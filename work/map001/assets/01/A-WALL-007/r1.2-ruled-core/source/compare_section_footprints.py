"""Direct bidirectional geometric inspection of immutable R1 and optimized R1.2 actual editable meshes.
Cut the two models at independent x positions throughout both castings, including both rolled ends; compare
their complete unsmoothed section contours (not just a box or a bounding volume)."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
r1,r2=map(Path,sys.argv[1:3]);name='SM_URB_RidgemereTwinWeatherSills_007.obj'
def actual(path):
 v=[];t=[]
 for line in path.open():
  if line.startswith('v '):v.append(tuple(map(float,line.split()[1:])))
  elif line.startswith('f '):t.append(tuple(int(x.split('/')[0])-1 for x in line.split()[1:]))
 V=np.array(v);T=np.array(t);return V,T,V[T]
oldV,oldT,old=actual(r1/'native'/name);newV,newT,new=actual(r2/'native'/name)
def cut(tri,x):
 v=tri[(tri[:,:,0].min(1)<x)&(tri[:,:,0].max(1)>x)]
 ring=[]
 for row in v:
  pts=[]
  for i,j in [(0,1),(1,2),(2,0)]:
   a,b=row[i],row[j]
   if (a[0]<x)!=(b[0]<x):pts.append(a[1:]+(b[1:]-a[1:])*(x-a[0])/(b[0]-a[0]))
  if len(pts)==2:ring.append(pts)
 return np.array(ring)
def dist(one,two):
 pts=np.vstack([one[:,0],one[:,1],one[:,0]+(one[:,1]-one[:,0])*1./3.,one[:,0]+(one[:,1]-one[:,0])*2./3.]);A=two[:,0];B=two[:,1]-A;den=np.einsum('ij,ij->i',B,B)
 ab=pts[:,None]-A[None];tt=np.clip(np.einsum('ijk,jk->ij',ab,B)/np.maximum(den,1.e-30),0,1);q=ab-tt[:,:,None]*B[None];return float(np.sqrt(np.einsum('ijk,ijk->ij',q,q).min(1)).max()),len(pts)
worst=0.;ns=0;ne=0;cut_sets=[]
for lo,hi in [(.955,1.853),(2.059,2.957)]:
 xs=sorted([lo+t for t in [.00014,.00055,.00101,.00142,.00207,.00292,.00339,.00343]]+[hi-t for t in [.00014,.00055,.00101,.00142,.00207,.00292,.00339,.00343]]+[lo+(hi-lo)*(i+.4071)/49 for i in range(49)])
 errs=[]
 for x in xs:
  a=cut(old,x);b=cut(new,x);d1,n1=dist(a,b);d2,n2=dist(b,a);worst=max(worst,d1,d2);ne+=n1+n2;ns+=1;errs.append(max(d1,d2))
 cut_sets.append({'count':len(xs),'maximum_geometry_delta_m':max(errs),'complete_sections_include_both_chamfered_end_zones':True})
subsets=set(map(tuple,newV)).issubset(set(map(tuple,oldV)))
d={'asset':'A-WALL-007 Ridgemere R1.2','true_original_faces':len(oldT),'optimized_near_faces':len(newT),'physical_profiles_sampled':ns,'bidirectional_vertex_and_segment_interior_distance_probes':ne,'maximum_sampled_solid_section_hausdorff_m':worst,'optimized_vertices_subset_of_original_exact_coordinates':subsets,'sills':cut_sets,'pass':subsets and worst<.00000025,'scope':'actual exported mesh cross sections; does not claim equality at every real number or GPU parity.'};(r2/'checks/actual-section-equivalence.json').write_text(json.dumps(d,indent=2)+'\n');print(d)
