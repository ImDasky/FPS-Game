#!/usr/bin/env python3
"""Dimensioned original graphite two-land insert fields. No generated noise, AO in pigment or fake metallic response."""
from pathlib import Path
import numpy as np,json,sys,hashlib,math
from PIL import Image
P=Path(__file__).parent;dp=Path(sys.argv[1]);dp.mkdir(parents=True,exist_ok=True)
dec=Path(sys.argv[2]);dec.parent.mkdir(parents=True,exist_ok=True);src=json.loads((P/'profile.json').read_text());knots=np.array(src['spline_x_height_derivative_mm']);per=6;TW,TH=src['tile_mm'];W,H=1152,768;SS=2
def h_profile(x):
 p=np.mod(x,6);idx=np.clip(np.searchsorted(knots[:,0],p,side='right')-1,0,len(knots)-2);l=knots[idx];r=knots[idx+1];d=r[...,0]-l[...,0];u=(p-l[...,0])/d
 return ((1+2*u)*(1-u)**2)*l[...,1]+(u*(1-u)**2)*d*l[...,2]+(u*u*(3-2*u))*r[...,1]+(u*u*(u-1))*d*r[...,2]
def sm(t):t=np.clip(t,0,1);return t*t*(3-2*t)
def roll(a,m):return (a+m*.5)%m-m*.5
def unit(gx,gy,scale=1):
 q=np.stack([-gx*scale,-gy*scale,np.ones_like(gx)],axis=-1);return q/np.linalg.norm(q,axis=-1)[...,None]
def gloss(x,y):
 # Geometrically explicit original contact arcs, per-tile periodic, feather to zero away from the raised primary land.
 land=sm((h_profile(x)-.63)/.25);cross=sm((h_profile(x)-.21)/.08)*(1-land)
 strike=np.zeros_like(x)
 for xc,yc,angle,length,rad,curve,weight in [(4.5,8.7,.28,16,.72,.10,.72),(20.5,34.1,-.33,19,.78,-.08,.84),(44.1,17.4,.42,23,1.25,.13,.83),(58.3,40.9,-.13,12,.84,-.14,.61),(36.,43.6,.61,8,.61,.1,.5)]:
  xx=roll(x-xc,TW);yy=roll(y-yc,TH);co=np.cos(angle);si=np.sin(angle);t=xx*co+yy*si;v=-xx*si+yy*co-curve*(t*t/length);strand=np.exp(-.5*(v/rad)**2)*(1-sm((abs(t)-length*.32)/(length*.18)));strike=np.maximum(strike,weight*strand)
 # Extruded drawing lines parallel V, never random pits. Wipe does not reach the recessed groove or cut a black scratch in pigment.
 segment=np.floor(x/6);lane=np.sin(2*np.pi*(x/TW*7))*.5+.5
 contact=land*(.19+.17*lane+.54*strike)
 return land,cross,contact,strike
def physical(x,y):
 mac=h_profile(x);land,second,wear,strike=gloss(x,y)
 # Parallel small tooling grooves in the exposed elastomer skin. The largest resolved bands 0.36–0.53mm, <12um.
 phase=2*np.pi*(x/TW*211+.085*np.sin(2*np.pi*y/TH)+.013*np.cos(4*np.pi*y/TH));s=.5+.5*np.cos(phase);g1=s**3
 g2=(.5+.5*np.cos(2*np.pi*(x/TW*139+.068*np.cos(2*np.pi*y/TH)+.12)))**4
 micro=(.0056*(.36-g1)+.0034*(.32-g2))*(1-.76*wear)
 # One fixed dark pigmented compound, not alternating painted ribs. Small localized graphite rubbed face shift.
 tint=1.75*wear+.28*(g2-.3)
 once=np.array([48.,50.,50.]);base=once+tint[...,None]*np.array([1.05,.83,.62])
 rr=.724-.135*land-.053*second-.225*wear+.012*(g1-.25)-.009*(g2-.22)
 return mac,micro,base,rr,land,wear
x=(np.arange(W*SS)+.5)*TW/(W*SS);y=TH-(np.arange(H*SS)+.5)*TH/(H*SS);xx,yy=np.meshgrid(x,y)
macro,micro,dye,rough,land,wear=physical(xx,yy);du=TW/(W*SS);dv=TH/(H*SS)
def slopes(h):return (np.roll(h,-1,axis=1)-np.roll(h,1,axis=1))/(2*du),-(np.roll(h,-1,axis=0)-np.roll(h,1,axis=0))/(2*dv)
def shrink(a):return a.reshape((H,SS,W,SS)+a.shape[2:]).mean(axis=(1,3))
def normals(h,scale):
 u=shrink(unit(*slopes(h),scale));u/=np.linalg.norm(u,axis=-1)[...,None];return np.rint((.5+.5*u)*255).astype(np.uint8)
# AO is channel only, native ao_light_affect=0; height-horizon response of the 6-mm asymmetric profile, not an occluded stripe painted in basecolor.
h=macro+micro;occ=np.zeros_like(h)
for k in range(12):
 a=k*np.pi/6;horizon=np.zeros_like(h)
 for d in (.14,.30,.55,.90,1.4,2.0,3.0,4.0,5.8):
  ix=int(round(d*np.cos(a)/du));iy=int(round(d*np.sin(a)/dv))
  if ix==0 and iy==0:continue
  horizon=np.maximum(horizon,(np.roll(np.roll(h,iy,0),ix,1)-h-.008)/np.hypot(ix*du,iy*dv))
 occ+=horizon*horizon/(1+horizon*horizon)
ao=1-.83*occ/12
# Downsample the homogeneous compound pigment alone; retain micron features in roughness/normals. No alpha/emission.
rgb=np.rint(shrink(dye).reshape(H//4,4,W//4,4,3).mean((1,3))).astype(np.uint8)
sc=np.rint(shrink(np.stack([ao,rough,wear],axis=-1))*255).astype(np.uint8)
maps={'BaseColor':rgb,'Surface':sc,'NormalGL_Micro':normals(micro,2.5),'NormalGL_Far':normals(h,1.),'Height16':np.rint(np.clip((shrink(h)+.012)/.972,0,1)*65535).astype(np.uint16)}
data={}
for n,a in maps.items():
 path=dp/('TEX_URB_RibbedGraphite_004_'+n+'.png');Image.fromarray(a).save(path,optimize=True);data[n]={'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'bytes':path.stat().st_size,'size':list(a.shape[:2][::-1])}
z={'id':'K-PLASTIC-004','source':'original continuous asymmetric two-rib section, periodic draw lay and crown-localized contact sweep; no third-party content/no original scan claim','mm_per_tile':[TW,TH],'body_thickness_mm':src['nominal_slab_mm'],'full_height_min_max_mm':[float(h.min()),float(h.max())],'runtime_macro_relief_mm':float(macro.max()-macro.min()),'source_micro_roughness_min_median_max':np.percentile(rough,[0,50,100]).tolist(),'source_reference_minmax_mm':[-.012,.96],'normal_near_storage_slope_multiplier':2.5,'near_material_normal_scale':.4,'channels':'sRGB BC, linear opaque AO/red, roughness/green, localized polished crown/blue. No metallic, alpha, emission or transparency. Near normal = original skin only, far normal = resolved skin + full rib profile.','fields':data}
assert (rough>0).all() and (rough<1).all() and (h.max()>.90) and (h.min()>-.012) and (not np.array_equal(maps['NormalGL_Micro'],maps['NormalGL_Far']))
dec.write_text(json.dumps(z,indent=2)+'\n');print(z['runtime_macro_relief_mm'],z['source_micro_roughness_min_median_max'],z['fields'])
