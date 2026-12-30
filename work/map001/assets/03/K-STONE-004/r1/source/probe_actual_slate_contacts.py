"""Actual exported triangle contact probes selected from real source color-role analysis (classification only; true height from physical field). Not generic fake mortar depths."""
from pathlib import Path
from PIL import Image
import numpy as np,json,hashlib
from scipy.ndimage import distance_transform_edt,binary_erosion
r=Path(__file__).resolve().parents[1];P=r/'production';E=r/'evidence';proof=json.load(open(E/'true-physical-material.json'));W=2370.;H=2048
a=np.asarray(Image.open(P/'TEX_Elmsward_SlateAlbedo.jpg'),dtype=float);d=np.asarray(Image.open(P/'TEX_Elmsward_SignedHeight16.png'),dtype=float)/65535*(proof['signed_height_mm_range'][1]-proof['signed_height_mm_range'][0])+proof['signed_height_mm_range'][0];mort=(a[...,0]-a[...,2]>18)&(a[...,0]>48);core=binary_erosion(mort,iterations=2);stone=(~mort)&(a[...,0]<105);dist,near=distance_transform_edt(~stone,return_indices=True);take=core&(dist>3)&(dist<20)
def load(file):
 v=[];f=[]
 for l in file.read_text().splitlines():
  if l.startswith('v '):v.append([float(i)for i in l.split()[1:]])
  if l.startswith('f '):f.append([int(i.split('/')[0])-1 for i in l.split()[1:]])
 return np.array(v)*1000,np.array(f)
cache={}
for x in range(2):
 for z in range(2):
  for tier in ['Near','Far']:
   v,F=load(P/f'SM_Elmsward_Slate_{x}_{z}_{tier}.obj');cache[x,z,tier]=v[F]
def actual(x,z,tier):
 ax=min(1,int(x/(W/2)));az=min(1,int(z/(W/2)));t=cache[ax,az,tier];mask=(t[:,:,0].min(1)<=x)&(t[:,:,0].max(1)>=x)&(t[:,:,2].min(1)<=z)&(t[:,:,2].max(1)>=z)
 for q in t[mask]:
  xy=q[:,[0,2]];M=np.column_stack((xy[0]-xy[2],xy[1]-xy[2]));c=np.linalg.solve(M,np.array([x,z])-xy[2]);b=np.r_[c,1-c.sum()]
  if min(b)>=-1e-8:return float(np.dot(b,q[:,1]))
 raise ValueError((x,z,tier))
# Spatially separated source contact probes retain the actual variety, not cherry-pick only deepest joints.
rows=[]
possible=np.where(take);selected=[]
for y0 in range(0,H,512):
 for x0 in range(0,H,512):
  hit=np.where(take[y0:y0+512,x0:x0+512])
  if not len(hit[0]):continue
  Y=hit[0]+y0;X=hit[1]+x0;dy=near[0,Y,X];dx=near[1,Y,X];dd=d[Y,X]-d[dy,dx];idx=np.argsort(dd)
  for percentile in [.1,.5,.9]:
   k=idx[int((len(idx)-1)*percentile)];j,i=int(Y[k]),int(X[k]);sj,si=int(near[0,j,i]),int(near[1,j,i]);x,z=(i+.5)*W/H,(j+.5)*W/H;xx,zz=(si+.5)*W/H,(sj+.5)*W/H
   a1=actual(x,z,'Near');a2=actual(xx,zz,'Near');b1=actual(x,z,'Far');b2=actual(xx,zz,'Far')
   rows.append({'source_mortar_mm':[x,z],'adjacent_stone_mm':[xx,zz],'source_relief_mortar_minus_slate_mm':float(d[j,i]-d[sj,si]),'actual_Near_mortar_minus_slate_mm':a1-a2,'actual_Far_mortar_minus_slate_mm':b1-b2,'near_vs_source_pair_error_mm':a1-a2-float(d[j,i]-d[sj,si])})
q={'scope':'48 source-position local pairs stratified across original 16 source regions with low/median/high authentic depths; actual native triangle intersections each tier. No all-joints-deep claim, source mostly flush.','pairs':len(rows),'near_actual_depth_median_mm':float(np.median([v['actual_Near_mortar_minus_slate_mm']for v in rows])),'near_actual_minmax_mm':[min(v['actual_Near_mortar_minus_slate_mm']for v in rows),max(v['actual_Near_mortar_minus_slate_mm']for v in rows)],'near_pair_p95_absolute_error_mm':float(np.percentile(abs(np.array([v['near_vs_source_pair_error_mm']for v in rows])),95)),'data':rows}
(E/'actual-native-slate-joint-triangle-probes.json').write_text(json.dumps(q,indent=2)+'\n');print(q['pairs'],q['near_actual_depth_median_mm'],q['near_actual_minmax_mm'],q['near_pair_p95_absolute_error_mm'])
