"""Actual exported triangle joint samples. Source 8-bit genuine height identifies horizontal bed rows; no albedo-based height. Select local mortar center and two actual higher clay flanks, report selection honestly."""
from pathlib import Path
from PIL import Image
from scipy.ndimage import gaussian_filter,gaussian_filter1d
from scipy.signal import find_peaks
import numpy as np,json
r=Path(__file__).resolve().parents[1];P=r/'production';E=r/'evidence';pr=json.loads((E/'true-physical-material.json').read_text());W=1000.;H=2048
D=(gaussian_filter(np.asarray(Image.open(P/'brown_brick_02_disp_2k.png'))[...,0].astype(np.float32)/255.,1.1,mode='wrap')-pr['zero_source_quantile'])*pr['geometry_calibration_mm_per_unit'];med=np.median(D,axis=1);rows,_=find_peaks(-gaussian_filter1d(med,8),distance=184,prominence=.25);rows=rows[(rows>60)&(rows<1988)]
def load(f):
 v=[];faces=[]
 for l in f.read_text().splitlines():
  if l.startswith('v '):v.append([float(i)for i in l.split()[1:]])
  elif l.startswith('f '):faces.append([int(i.split('/')[0])-1 for i in l.split()[1:]])
 return np.asarray(v)*1000,np.asarray(faces)
cache={}
for i in range(2):
 for j in range(2):
  for tier in ['Near','Far']:
   v,F=load(P/f'SM_Tallowick_BuffBrick_{i}_{j}_{tier}.obj');cache[i,j,tier]=v[F]
def actual(i,j,tier):
 x,z=(i+.5)*W/H,(j+.5)*W/H;t=cache[min(1,int(x/(W/2))),min(1,int(z/(W/2))),tier];mask=(t[:,:,0].min(1)<=x)&(t[:,:,0].max(1)>=x)&(t[:,:,2].min(1)<=z)&(t[:,:,2].max(1)>=z)
 for q in t[mask]:
  X=q[:,[0,2]];b=np.linalg.solve(np.column_stack((X[0]-X[2],X[1]-X[2])),[x-X[2,0],z-X[2,1]]);b=np.r_[b,1.-b.sum()]
  if min(b)>=-1e-8:return float(np.dot(b,q[:,1]))
 raise ValueError((i,j,tier))
checks=[];rejected=0
for row in rows:
 for xp in [170,380,620,850,1080,1300,1530,1760,1910]:
  q=int(row-22+np.argmin(D[row-22:row+23,xp]));flank=[q-54,q+54];lv=[float(D[f,xp])for f in flank];center=float(D[q,xp]);
  if min(lv)-center<.50:rejected+=1;continue # excludes actual intersections with another deep mortar crossing; record discarded candidates.
  src=center-np.mean(lv);near=actual(xp,q,'Near')-np.mean([actual(xp,j,'Near')for j in flank]);far=actual(xp,q,'Far')-np.mean([actual(xp,j,'Far')for j in flank]);checks.append({'row_px':int(row),'actual_source_center_xy_px':[int(xp),q],'flanks_y_px':flank,'source_joint_minus_faces_mm':float(src),'near_actual_triangle_joint_minus_faces_mm':float(near),'far_actual_triangle_joint_minus_faces_mm':float(far),'near_vs_source_error_mm':float(near-src),'planar_negative_mm':0.})
assert len(checks)>=12, (rows,len(checks))
n=np.array([q['near_actual_triangle_joint_minus_faces_mm']for q in checks]);e=np.array([q['near_vs_source_error_mm']for q in checks]);d={'scope':'Representative source-confirmed bed joints with two actual source higher flanks. Candidate intersections with adjacent vertical joints excluded before comparing native triangle shapes; no claim every brick seam identical. 54 pixels / ~26.37mm offset each side.','detected_source_rows_px':rows.tolist(),'accepted_source_pairs':len(checks),'rejected_intersections_or_shallow_source_pairs':rejected,'actual_near_joint_minus_faces_mm_quantiles':[float(q)for q in np.percentile(n,[0,5,50,95,100])],'near_actual_source_error_p95_mm':float(np.percentile(abs(e),95)),'actual_recessed_fraction':float(np.mean(n<0)),'data':checks};(E/'actual-native-brick-joint-probes.json').write_text(json.dumps(d,indent=2)+'\n');print({k:v for k,v in d.items()if k!='data'})
