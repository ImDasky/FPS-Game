"""Actual native triangle probes on separately diagnosed horizontal cast joints. Actual original height field selects rows, and triangle spatial intersections provide independent physical evidence. No measured survey claim."""
from pathlib import Path
from PIL import Image
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks
import numpy as np,json
r=Path(__file__).resolve().parents[1];P=r/'production';E=r/'evidence';proof=json.loads((E/'true-physical-material.json').read_text());W=2102.3159;H=2048
D=np.asarray(Image.open(P/'TEX_Tavernell_SignedHeight16.png'),dtype=float)/65535*(proof['signed_height_mm_range'][1]-proof['signed_height_mm_range'][0])+proof['signed_height_mm_range'][0]
med=np.median(D[:,360:1880],axis=1);pks,_=find_peaks(-gaussian_filter1d(med,3),distance=180,prominence=.8);pks=pks[(pks>45)&(pks<1995)]
def load(file):
 v=[];f=[]
 for l in file.read_text().splitlines():
  if l.startswith('v '):v.append([float(i)for i in l.split()[1:]])
  elif l.startswith('f '):f.append([int(i.split('/')[0])-1 for i in l.split()[1:]])
 return np.asarray(v)*1000,np.asarray(f)
cache={}
for x in range(2):
 for z in range(2):
  for tier in ['Near','Far']:
   v,F=load(P/f'SM_Tavernell_CastPanel_{x}_{z}_{tier}.obj');cache[x,z,tier]=v[F]
def actual(i,j,tier):
 x,z=(i+.5)*W/H,(j+.5)*W/H;t=cache[min(1,int(x/(W/2))),min(1,int(z/(W/2))),tier];mask=(t[:,:,0].min(1)<=x)&(t[:,:,0].max(1)>=x)&(t[:,:,2].min(1)<=z)&(t[:,:,2].max(1)>=z)
 for q in t[mask]:
  X=q[:,[0,2]];b=np.linalg.solve(np.column_stack((X[0]-X[2],X[1]-X[2])),[x-X[2,0],z-X[2,1]]);b=np.r_[b,1.-b.sum()]
  if min(b)>=-1e-8:return float(np.dot(b,q[:,1]))
 raise ValueError((i,j,tier))
rows=[]
for row in pks:
 for i in [400,640,860,1180,1400,1725]:
  j=row-16+np.argmin(D[row-16:row+17,i]);flank=[j-24,j+24];s=float(D[j,i]-np.mean(D[flank,i]));ne=actual(i,j,'Near')-np.mean([actual(i,x,'Near')for x in flank]);fa=actual(i,j,'Far')-np.mean([actual(i,x,'Far')for x in flank]);rows.append({'joint_source_row_px':int(row),'capture_position_px':[int(i),int(j)],'flanks_px':[int(x)for x in flank],'signed_source_trough_minus_flanks_mm':s,'actual_Near_trough_minus_flank_mm':float(ne),'actual_Far_trough_minus_flank_mm':float(fa),'actual_Near_vs_source_mm':float(ne-s),'actual_planar_negative_mm':0.})
a=np.array([q['actual_Near_trough_minus_flank_mm']for q in rows]);e=np.array([q['actual_Near_vs_source_mm']for q in rows]);out={'scope':'Independent triangle registration probes on photographed panel joints only. Positive/negative mixed local seam shape retained; 24 source pixels (~24.6mm) to either flank. Raised vertical rib not calibrated by these probes.','detected_source_joint_rows_px':pks.tolist(),'actual_pairs':len(rows),'actual_near_trough_vs_flanks_quantiles_mm':np.percentile(a,[0,5,50,95,100]).tolist(),'actual_near_relative_error_p95_mm':float(np.percentile(abs(e),95)),'recessed_fraction':float(np.mean(a<0)),'data':rows};(E/'actual-native-cast-joint-probes.json').write_text(json.dumps(out,indent=2)+'\n');print({k:v for k,v in out.items()if k!='data'})
