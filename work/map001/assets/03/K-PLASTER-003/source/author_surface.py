#!/usr/bin/env python3
"""Farrow floated cement render. Original modeled tool contacts, exposed sand and skim loss; no scan/no image donor.
Millimeters within one 384 mm chart. Images sample pixel centres; the dedicated mesh-height data samples GRID JOINTS.
Run source/author_surface.py OUTPUT to rebuild the authored raster fields; never touches other work."""
from pathlib import Path
import sys, json, math, hashlib
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
D=Path(sys.argv[1]);D.mkdir(parents=True,exist_ok=True)
MM=384.;N=1536;C=256;step=MM/N
n=np.arange(N,dtype=np.float32)+.5; X,Y=np.meshgrid(n*step,n*step)
def wrap(d):return (d+MM/2)%MM-MM/2
def smooth(t):
 t=np.clip(t,0.,1.);return t*t*(3-2*t)
# Hand-set centre, attitude, span, curvature, blade load, release and blade marks.
# Curves reuse neither an image nor a random noise generator. The start/lift of each course is individually authored.
strokes=[
 (53,48,-13,148,18,.34,.28,1),(178,74,9,156,-14,.29,.57,0),(314,54,-22,131,11,.46,.22,1),
 (22,138,-34,138,17,.42,.38,1),(147,150,-18,180,29,.36,.76,1),(289,145,-3,149,-20,.27,.64,0),
 (52,231,15,170,-19,.33,.45,0),(183,244,-36,170,25,.48,.35,1),(318,228,-18,142,11,.31,.70,1),
 (17,324,-20,158,17,.37,.60,1),(159,329,7,152,-22,.31,.40,0),(293,320,-31,184,19,.47,.67,1),
 (365,375,-8,115,-14,.20,.22,0),(224,16,-26,110,9,.16,.76,0),(93,201,-7,84,6,.19,.68,0)]
wearspots=[(96,111,28,19,.72),(101,91,21,13,.44),(321,268,34,14,.83),(293,282,16,9,.57),(14,23,29,13,.42)]
def fields(x,y):
 h=np.zeros_like(x); comp=h.copy();lap=h.copy(); thickness=h.copy();wear=h.copy()
 for i,(cx,cy,a,L,k,load,lift,nick) in enumerate(strokes):
  t=np.deg2rad(a);u=wrap(x-cx)*np.cos(t)+wrap(y-cy)*np.sin(t);v=-wrap(x-cx)*np.sin(t)+wrap(y-cy)*np.cos(t)
  # A finite arcing tool path with one or two shallow blade scratches. Project to the nearest curved course.
  s=np.clip(u,-L/2,L/2)
  for _ in range(2):
   yp=2*k*s/(L*L/4);yd=k*((s/(L/2))**2-.48)
   s=np.clip(s-((s-u)+(yd-v)*yp)/(1+yp*yp+(yd-v)*(2*k/(L*L/4))),-L/2,L/2)
  q=s/(L/2);phase=.42*i
  sway=.68*np.sin(s*.11+phase)+.29*np.sin(s*.29-phase)
  d=(v-k*(q*q-.48)-sway)/np.sqrt(1+(2*k*s/(L*L/4))**2)
  taper=(1-smooth((abs(u)/(L/2)-.64)/.36))*(.6+.4*smooth((q+1)/.4))
  if nick:
   taper=taper*(1-.47*np.exp(-((q-(lift-.37))/.067)**2))
  spread=1.5+(.57+.34*np.cos(phase+s*.03))*(.7+np.maximum(0,q))
  crown=np.exp(-.5*(d/spread)**2)
  # Asymmetric piled outer edge plus flattened blade footprint, no embossed line on both sides.
  bed=np.exp(-.5*((d+10.3)/(7.1+.6*np.cos(phase)))**2)
  h+=load*taper*(crown-.28*bed);lap+=taper*crown;comp+=taper*bed
  if nick:
   # Tiny opposed groove either side of the float mark, intermittent, not repeated stripe sampling.
   gate=taper*smooth((q+.76)/.19)*(1-smooth((q-.24)/.36))
   h-=.031*gate*np.exp(-.5*((d+4.9)/.7)**2)
  thickness+=.055*taper*(smooth((d+28)/12)-smooth((d+2)/11))
 for i,(cx,cy,rx,ry,amt) in enumerate(wearspots):
  dx=wrap(x-cx);dy=wrap(y-cy);a=(.38,-.42,.67,.91,-.8)[i];u=(dx*np.cos(a)+dy*np.sin(a))/rx;v=(-dx*np.sin(a)+dy*np.cos(a))/ry
  rr=np.sqrt(u*u+v*v);theta=np.arctan2(v,u)
  irregular=1+.12*np.sin(3*theta+.7*i)+.09*np.cos(5*theta-.4*i)+.08*np.sin(7*theta+.3*i)
  wear+=amt*(1-smooth((rr/irregular-.50)/.51))
 wear=np.clip(wear,0,1);comp=np.clip(comp,0,1);lap=np.clip(lap,0,1)
 h+=thickness-.155*wear;return h.astype('f'),comp.astype('f'),lap.astype('f'),wear.astype('f')
h,comp,lap,wear=fields(X,Y); macro=h.copy()
# Discrete original sand and pore shapes. Covered sand has very little protrusion; exposed, matte mineral
# windows occur in the specific broad skim-loss areas above. Never use unconditioned RGB/pixel noise.
sand=np.zeros_like(h); pit=np.zeros_like(h); warm=np.zeros_like(h); cool=np.zeros_like(h); rng=np.random.default_rng(2301)
def imprint(cx,cy,rx,ry,angle,seed):
 ix=np.arange(int(np.floor((cx-1.6*max(rx,ry))/step)),int(np.ceil((cx+1.6*max(rx,ry))/step)))
 iy=np.arange(int(np.floor((cy-1.6*max(rx,ry))/step)),int(np.ceil((cy+1.6*max(rx,ry))/step)))
 px=(ix+.5)*step-cx;py=(iy+.5)*step-cy;u=px[None,:]*np.cos(angle)+py[:,None]*np.sin(angle);v=-px[None,:]*np.sin(angle)+py[:,None]*np.cos(angle)
 theta=np.arctan2(v/ry,u/rx);curve=1+.075*np.cos(3*theta+seed)+.046*np.sin(4*theta-seed)
 radius=np.sqrt((u/rx)**2+(v/ry)**2)/curve
 return np.ix_(iy%N,ix%N),radius
for i in range(14200):
 cx,cy=rng.uniform(0,MM,size=2);rx=.22+.89*rng.beta(1.2,4.2);ry=rx*rng.uniform(.48,.92); idx,rad=imprint(cx,cy,rx,ry,rng.uniform(0,math.pi),rng.uniform(0,6.28))
 exposed=wear[int(cy/step)%N,int(cx/step)%N];pack=comp[int(cy/step)%N,int(cx/step)%N]
 w=np.sqrt(np.clip(1-rad**2,0,1));strength=(.019+.091*exposed**.65)*(.8+.2*(1-pack))
 h[idx]+=strength*w;sand[idx]=np.maximum(sand[idx],w*(.15+.85*exposed))
 if i%3==0:warm[idx]+=w*(.13+.87*exposed)
 elif i%5==0:cool[idx]+=w*(.11+.89*exposed)
for i in range(1170):
 cx,cy=rng.uniform(0,MM,size=2);rx=.3+.95*rng.beta(1.1,3.8);ry=rx*rng.uniform(.49,.90);idx,rad=imprint(cx,cy,rx,ry,rng.uniform(0,math.pi),rng.uniform(0,6.28))
 pack=comp[int(cy/step)%N,int(cx/step)%N];w=(1-smooth((rad-.3)/.72))*(1-.72*pack)
 h[idx]-=(.042+.075*rng.random())*w;pit[idx]=np.maximum(pit[idx],w)
# Soft patina follows individual broad blade footprints, relief and worn skim, not baked illumination.
col=np.stack([158+1.8*comp+2.6*lap-10*wear+4.3*warm-2.2*cool,
              153+1.5*comp+2.3*lap-10*wear+2.2*warm-.8*cool,
              140+1.0*comp+2.0*lap-8*wear-.8*warm+2.4*cool],axis=2)
rough=np.clip(.808-.185*comp+.065*wear-.038*lap+.036*sand+.025*pit,.53,.955)
ao=np.clip(1-.126*pit-.026*np.maximum(0,comp-.38)-.028*wear,.79,1)
q8=lambda x:np.uint8(np.rint(np.clip(x,0,1)*255))
def png(name,data):Image.fromarray(data).save(D/name,optimize=True)
png('Farrow_BaseColor.png',np.uint8(np.rint(np.clip(col,0,255))));png('Farrow_AO_Rough_Wear.png',np.stack([q8(ao),q8(rough),q8(wear)],axis=2))
# Tileable mesh chart: quantize 256x256 grid of metric macro heights separately as a noncolor (uncompressed) map.
# RGB Hi/Lo not needed: the calibrated -0.32 to +0.76mm range permits <2.12 micrometre quantization error.
grid=np.arange(C,dtype=np.float32)*(MM/C);gx,gy=np.meshgrid(grid,grid)
m=fields(gx,gy)[0];low=-.32;high=.76;assert m.min()>=low and m.max()<=high
Q=q8((m-low)/(high-low));png('Farrow_MeshHeight.png',Q)
gridmm=(Q.astype('f')/255*(high-low)+low)
co=np.stack([Y*C/MM,X*C/MM]);interp=map_coordinates(gridmm,co,order=1,mode='grid-wrap')
def normal(f):
 sx=(np.roll(f,-1,axis=1)-np.roll(f,1,axis=1))/(2*step);sy=(np.roll(f,-1,axis=0)-np.roll(f,1,axis=0))/(2*step)
 xyz=np.stack([-sx,sy,np.ones_like(f)],axis=2);xyz/=np.linalg.norm(xyz,axis=2,keepdims=True)
 return q8(xyz*.5+.5)
png('Farrow_NormalPhysical.png',normal(h-interp));png('Farrow_NormalFlat.png',normal(h));png('Farrow_Height16.png',np.uint16(np.rint(np.clip((h-low)/(high-low),0,1)*65535)))
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
report={'id':'K-PLASTER-003','authorship':'Original synthetic physical construction game art; no scan, no retrieved image, no empirical field-material certification.','units':'mm','tile_mm':MM,'resolution':N,'coarse_N':C,'mesh_height_range_calibration_mm':[low,high],'sampled_macro_extent_mm':[float(m.min()),float(m.max())],'dense_extent_mm':[float(h.min()),float(h.max())],'high16_clipped_count':int(np.sum((h<low)|(h>high))),'sampled_worn_fraction_above_0.1':float(np.mean(wear>.1)),'roughness_p1_p50_p99':np.percentile(rough,[1,50,99]).tolist(),'process':{'finite_blade_courses':len(strokes),'individually_localized_worn_skim_regions':len(wearspots),'individual_subsurface_sand_lenses':14200,'individual_gas_or_pullout_pores':1170},'channels':{'BaseColor':'sRGB, no baked shadows','AO_Rough_Wear':'linear R=short-range occlusion, G=roughness B=skim loss, no metallic','MeshHeight':'256x256 L8 grid vertices (-.32 to +.76 mm)','NormalPhysical':'OpenGL tangent normal from remaining h after bilinear coarse-grid reconstruction','NormalFlat':'OpenGL tangent normal from full original height','Height16':'1536 square calibrated full height, editable source'} ,'files':{f.name:{'bytes':f.stat().st_size,'sha256':sha(f)} for f in sorted(D.glob('Farrow_*.png'))}}
(D/'original-fields.json').write_text(json.dumps(report,indent=2)+'\n')
