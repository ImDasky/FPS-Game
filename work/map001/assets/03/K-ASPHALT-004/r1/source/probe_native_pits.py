"""Actual finite asphalt depression sample pairs from final exported OBJ triangles. Source minima and ring separation first; independent query native triangles, no planar cheats or gameplay collision change."""
from pathlib import Path
from PIL import Image
from scipy.ndimage import gaussian_filter,minimum_filter
import numpy as np,json
r=Path(__file__).resolve().parents[1];P=r/'production';E=r/'evidence';pr=json.loads((E/'true-physical-material.json').read_text());W=1250.;H=1024
D=(gaussian_filter(np.asarray(Image.open(P/'Asphalt023S_1K-JPG_Displacement.jpg')).astype(np.float32)/255.,2.5,mode='wrap')-pr['zero_source_quantile'])*pr['geometry_calibration_mm_per_unit']
def load(f):
 v=[];faces=[]
 for L in f.read_text().splitlines():
  if L.startswith('v '):v.append([float(i)for i in L.split()[1:]])
  elif L.startswith('f '):faces.append([int(i.split('/')[0])-1 for i in L.split()[1:]])
 return np.asarray(v)*1000,np.asarray(faces)
cache={}
for i in range(2):
 for j in range(2):
  for tier in ['Near','Far']:
   v,F=load(P/f'SM_Halewick_SmoothAsphalt_{i}_{j}_{tier}.obj');cache[i,j,tier]=v[F]
def actual(i,j,tier):
 x,z=(i+.5)*W/H,(j+.5)*W/H;t=cache[min(1,int(x/(W/2))),min(1,int(z/(W/2))),tier];mask=(t[:,:,0].min(1)<=x)&(t[:,:,0].max(1)>=x)&(t[:,:,2].min(1)<=z)&(t[:,:,2].max(1)>=z)
 for q in t[mask]:
  X=q[:,[0,2]];b=np.linalg.solve(np.column_stack((X[0]-X[2],X[1]-X[2])),[x-X[2,0],z-X[2,1]]);b=np.r_[b,1.-b.sum()]
  if min(b)>=-1e-8:return float(np.dot(b,q[:,1]))
 raise ValueError((i,j,tier))
# Source-confirmed scars: broad independent minima separated by 100 mm, visible pits not every tiny pore.
sm=gaussian_filter(D,1.2,mode='wrap');m=minimum_filter(sm,size=41,mode='wrap');ys,xs=np.where((sm==m)&(sm < -.14));coords=sorted(zip(xs,ys),key=lambda ij:sm[ij[1],ij[0]])
ring=[(round(15*np.cos(t)),round(15*np.sin(t))) for t in np.linspace(0,2*np.pi,12,endpoint=False)]
checks=[];rejected=0
for x,z in coords:
 if not 17<x<1007 or not 17<z<1007:rejected+=1;continue
 rim=[(x+i,z+j)for i,j in ring];source=float(D[z,x]-np.mean([D[j,i]for i,j in rim]))
 if source>-.18:rejected+=1;continue
 nr=actual(x,z,'Near')-np.mean([actual(i,j,'Near')for i,j in rim]);fr=actual(x,z,'Far')-np.mean([actual(i,j,'Far')for i,j in rim]);checks.append({'source_xy_px':[int(x),int(z)],'ring_radius_m':15*W/H/1000,'source_center_minus_rim_mm':source,'native_near_center_minus_rim_mm':float(nr),'native_far_center_minus_rim_mm':float(fr),'planar_negative_mm':0.,'near_source_error_mm':float(nr-source)})
n=np.array([q['native_near_center_minus_rim_mm']for q in checks]);e=np.array([q['near_source_error_mm']for q in checks]);d={'scope':'All eligible independently detected shallow scar minima: 41px local minima, measured actual 12-point 18.31mm radius rim, only preselected source depression >0.18mm; excludes source-edge sample. No exhaustive pore or collision claim. Source-slope inferred metric, not survey.','candidate_count':len(coords),'rejected_source_edge_or_shallow':rejected,'selected_actual_native_pairs':len(checks),'near_recessed_fraction':float(np.mean(n<0)),'native_near_center_minus_rim_mm_quantiles':[float(q)for q in np.percentile(n,[0,5,50,95,100])],'near_actual_source_error_p95_mm':float(np.percentile(abs(e),95)),'data':checks};(E/'actual-native-fine-pit-probes.json').write_text(json.dumps(d,indent=2)+'\n');print({k:v for k,v in d.items()if k!='data'})
