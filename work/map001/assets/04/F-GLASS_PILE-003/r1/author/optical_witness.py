"""Measured actual CPU rendered background contrast through actual source glass geometry. 
Not a Godot screen-texture render, not a spectral measurement. Actual same-camera floor-only negative.
"""
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np,json,hashlib
from scipy.ndimage import binary_erosion
p=Path(__file__).resolve().parents[1];src=json.loads((p/'proof/source-geometry.json').read_text());v=p/'proof/visual/refined'
a=Image.open(v/'optical-check.png').convert('RGB');b=Image.open(v/'optical-floor-only.png').convert('RGB');W,H=a.size;assert b.size==a.size
A=np.asarray(a).astype(float)/255;B=np.asarray(b).astype(float)/255;A=A@np.array([.2126,.7152,.0722]);B=B@np.array([.2126,.7152,.0722])
eye=np.array([-.027,.185,.09]);target=np.array([-.014,.005,.0018]);forward=target-eye;forward/=np.linalg.norm(forward)
right=np.cross(forward,[0,0,1.]);right/=np.linalg.norm(right);up=np.cross(right,forward);focal=W*63/36
def project(p3):
 rel=p3-eye;dep=rel@forward;return np.column_stack((W/2+(rel@right)*focal/dep,H/2-(rel@up)*focal/dep))
rows=[]
for k in ['BroadClear','GreenCorner','GreenTriangle']:
 q=src[k]['tiers']['Near'];poly=np.array(q['outline_world_mm'])*.001
 # Actual source physical outline at authored top surface. Erosion ensures actual interior rather than fractured rims.
 p3=np.column_stack((poly[:,0],-poly[:,1],np.ones(len(poly))*q['original_nominal_face_thickness_mm']*.001));xy=project(p3)
 im=Image.new('L',(W,H));ImageDraw.Draw(im).polygon([tuple(x)for x in xy],fill=255)
 mask=np.array(im)>0;mask=binary_erosion(mask,iterations=12)
 if mask.sum()<100:continue
 c=A[mask];d=B[mask]
 cr=float(np.quantile(c,.90)-np.quantile(c,.10));dr=float(np.quantile(d,.90)-np.quantile(d,.10));best=[]
 # Report measured correlation without claiming refraction parity, then actual bounded displaced-pixel registration as separate value.
 raw=float(np.corrcoef(c,d)[0,1])
 for dx in range(-9,10):
  for dy in range(-3,4):
   f=np.roll(np.roll(B,dy,axis=0),dx,axis=1)[mask]
   if f.std()>1e-6 and c.std()>1e-6:best.append((float(np.corrcoef(c,f)[0,1]),dx,dy))
 best=max(best)if best else(None,0,0)
 rows.append({'actual_source_shard':k,'interior_projected_roi_pixels':int(mask.sum()),'actual_through_glass_quantile_10_90_luma_contrast':cr,'floor_only_quantile_10_90_luma_contrast':dr,'raw_same_pixel_luma_correlation':raw,'best_bounded_shift_correlation':best[0],'best_shift_px':[best[1],best[2]],'scope':'CPU actual shaded source; glare, thickness/light-path approximation and true refraction can shift pixels. Do not use as native GPU proof or optical calibration.'})
f=p/'proof/optical-transmission-witness.json';f.write_text(json.dumps({'source_files':[{'path':str(q.relative_to(p)),'sha256':hashlib.sha256(q.read_bytes()).hexdigest()}for q in [v/'optical-check.png',v/'optical-floor-only.png']],'rows':rows,'camera':'actual matched CPU source same view and light, glass rendered vs all true glass hidden only, calibration floor strips test-only; actual closed source glass geometry projected to eroded mask. Render uses disclosed thin shadow ray-only throughput approximation.'},indent=2)+'\n')
print(rows)
