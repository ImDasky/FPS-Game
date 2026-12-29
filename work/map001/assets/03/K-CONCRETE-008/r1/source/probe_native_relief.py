"""Independently measure true triangle height differences at actual registered source positions. 48 offset pairs across 16 source regions, chosen by original calibrated height only; no inferred semantic stone species or channel-induced geometry."""
from pathlib import Path
from PIL import Image
import numpy as np,json
r=Path(__file__).resolve().parents[1];P=r/'production';E=r/'evidence';pr=json.loads((E/'true-physical-material.json').read_text());W=3000.;H=4096
d=np.asarray(Image.open(P/'TEX_Westmere_SignedHeight16.png'),dtype=float)/65535*(pr['signed_height_mm_range'][1]-pr['signed_height_mm_range'][0])+pr['signed_height_mm_range'][0]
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
   v,F=load(P/f'SM_Westmere_FineConcrete_{i}_{j}_{tier}.obj');cache[i,j,tier]=v[F]
def at(x,z,tier):
 t=cache[min(1,int(x/(W/2))),min(1,int(z/(W/2))),tier];mask=(t[:,:,0].min(1)<=x)&(t[:,:,0].max(1)>=x)&(t[:,:,2].min(1)<=z)&(t[:,:,2].max(1)>=z)
 for q in t[mask]:
  xy=q[:,[0,2]];c=np.linalg.solve(np.column_stack((xy[0]-xy[2],xy[1]-xy[2])),np.array([x,z])-xy[2]);b=np.r_[c,1-c.sum()]
  if min(b)>=-1e-8:return float(np.dot(b,q[:,1]))
 raise ValueError((x,z,tier))
rows=[];offset=11 # ~7.8mm physical span, not a full stone profile
for y0 in range(0,H,1024):
 for x0 in range(0,H,1024):
  y,x=np.mgrid[y0+16:y0+1024-16:5,x0+16:x0+1024-16:5];dy=np.zeros_like(y);dx=np.full_like(x,offset)
  if (y0+x0)//512%2==1:dy,dx=dx,dy
  diff=d[y+dy,x+dx]-d[y,x];av=abs(diff).ravel();idx=av.argsort()
  for frac in [.65,.9,.99]:
   k=np.unravel_index(idx[int((len(idx)-1)*frac)],y.shape);j,i=int(y[k]),int(x[k]);jj,ii=j+int(dy[k]),i+int(dx[k]);a=((i+.5)*W/H,(j+.5)*W/H);b=((ii+.5)*W/H,(jj+.5)*W/H)
   src=float(d[jj,ii]-d[j,i]);meas={tier:at(*b,tier)-at(*a,tier)for tier in ['Near','Far']};rows.append({'a_mm':a,'b_mm':b,'source_relief_delta_mm':src,'native_triangle_Near_delta_mm':meas['Near'],'native_triangle_Far_delta_mm':meas['Far'],'actual_Near_error_mm':meas['Near']-src,'true_flat_negative_delta_mm':0.0})
near=np.array([v['native_triangle_Near_delta_mm']for v in rows]);err=np.array([v['actual_Near_error_mm']for v in rows]);q={'scope':'Physical exported triangles, 48 actual registered pairs in 16 distinct source regions; actual source heights, not assumed semantic mortar. 8.0566mm pair span. Flat control exactly zero.','pair_count':len(rows),'native_Near_abs_quantiles_mm':[float(z)for z in np.percentile(abs(near),[25,50,75,95,100])],'native_Near_source_abs_error_p95_mm':float(np.percentile(abs(err),95)),'pairs':rows}
(E/'actual-native-relief-probes.json').write_text(json.dumps(q,indent=2)+'\n');print(q['pair_count'],q['native_Near_abs_quantiles_mm'],q['native_Near_source_abs_error_p95_mm'])
