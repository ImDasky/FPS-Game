"""Independent planar cut through the ACTUAL exported node surfaces. Local
polar plane not aligned with any mesh vertex. Tests fabrication-surface overlap
as game geometry only. No hardware engineering claim."""
import argparse,json,math,hashlib
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--native',required=True,type=Path);p.add_argument('--out',required=True,type=Path);a=p.parse_args();doc=json.loads(a.native.read_text());out={}
def shape(data,theta):
 v=np.array(data['v']);tri=np.array(data['ix']).reshape((-1,3));signed=v[:,2]*math.cos(theta)-v[:,0]*math.sin(theta)
 which=np.where((signed[tri].min(axis=1)<0)&(signed[tri].max(axis=1)>0))[0];lines=[]
 for j in which:
  ii=tri[j];pts=[]
  for k,l in [(0,1),(1,2),(2,0)]:
   i0,i1=ii[k],ii[l]
   if signed[i0]*signed[i1]<0:
    tt=signed[i0]/(signed[i0]-signed[i1]);q=v[i0]*(1-tt)+v[i1]*tt
    radial=q[0]*math.cos(theta)+q[2]*math.sin(theta)
    if radial>=-1.e-9:pts.append((max(0,radial),q[1]))
  if len(pts)==2 and np.linalg.norm(np.subtract(*pts))>1e-9:lines.append(pts)
 return lines
def intervals(segments,ys):
 inter=[[]for _ in ys]
 for (r0,y0),(r1,y1) in segments:
  if abs(y0-y1)<1e-11:continue
  mask=np.where(((y0>ys)!=(y1>ys)))[0]
  for i in mask:inter[i].append(r0+(r1-r0)*((ys[i]-y0)/(y1-y0)))
 ret=[]
 for x in inter:
  x=sorted(x)
  if len(x)%2==1:x=[0.]+x # axis fan: planar untilted ray touches r=0 segment
  ret.append(list(zip(x[::2],x[1::2])))
 return ret
ys=np.arange(-.0059,.0632,.00005)+.000013
angles=[.011+.0887*i for i in range(17)]
for tier in ['near','far']:
 raw=doc[tier];names=list(raw);pairs={}
 for theta in angles:
  bands=[intervals(shape(raw[n],theta),ys)for n in names]
  for i in range(5):
   for j in range(i+1,5):
    overlap=np.zeros(len(ys));wx=[]
    for n,y in enumerate(ys):
     for aa,bb in bands[i][n]:
      for cc,dd in bands[j][n]:
       w=max(0,min(bb,dd)-max(aa,cc));overlap[n]+=w
       if w>1e-10:wx.append([w,float(y),max(aa,cc),min(bb,dd)])
    if wx:
     peak=max(wx);t=f'{names[i].split("_")[0]}-{names[j].split("_")[0]}';d2={'largest_radial_overlap_mm':peak[0]*1000,'peak_y_mm':peak[1]*1000,'peak_span_radius_mm':[peak[2]*1000,peak[3]*1000],'integrated_cross_section_mm2':float(overlap.sum()*.00005*1.e6),'theta':theta}
     if t not in pairs or pairs[t]['integrated_cross_section_mm2']<d2['integrated_cross_section_mm2']:pairs[t]=d2
 out[tier]=pairs
res={'asset':'O-ILIGHT-006','source':hashlib.sha256(a.native.read_bytes()).hexdigest(),'scope':'17 distinct nonaxis-aligned radial sections per tier; 50 µm vertical sample spacing, 10 material-pair comparisons per section. Non-volumetric contact planes are intentionally not counted as interference. No mechanical safety claim.','angular_samples_rad':angles,'heights_per_section':len(ys),'surface_pairs_evaluated':len(angles)*2*10,'positive_section_interiors_by_pair':out};a.out.write_text(json.dumps(res,indent=2)+'\n');print(json.dumps(out,indent=1))
