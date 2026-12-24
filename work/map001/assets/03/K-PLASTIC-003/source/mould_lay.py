#!/usr/bin/env python3
"""Create an original fictitious quiet mould-lay field from bounded physical stroke sweeps, not photographed pigment, grunge, white noise or a real polymer specification. All physical dimensions in mm except where stated."""
import argparse,json,hashlib
from pathlib import Path
from PIL import Image
import numpy as np
A=argparse.ArgumentParser(description=__doc__);A.add_argument('destination',type=Path);A.add_argument('receipt',type=Path);A.add_argument('--reference-r1',action='store_true',help='Rebuild original overstrong roughness release proof, including original full-size pigment');A.add_argument('--full-pigment-reference',action='store_true',help='Test pigment compaction without altering the calibrated physical field');args=A.parse_args();root=args.destination;root.mkdir(parents=True,exist_ok=True)
rng=np.random.default_rng(792381);W,H=1024,768;L,B=64.,48.;dx=L/W;dy=B/H
x=(np.arange(W)+.5)*dx;y=(np.arange(H)+.5)*dy;u,v=np.meshgrid(x,y);tau=2*np.pi
h=np.zeros((H,W),dtype=float);pressure=np.zeros_like(h);land=np.zeros_like(h);ridges=np.zeros_like(h);groups=[]
# Each row is a pass of the mould finishing tool with a slightly different drag angle.
# Broken, rounded runouts and depressed cores plus raised flanks within a pass are meaningful. No row extends uniformly across the tile.
for gi in range(41):
 yc=(gi+rng.uniform(.1,.9))*B/41; angle=rng.uniform(-.093,.093)
 bank=rng.uniform(.48,1.28);phase=rng.uniform(0,tau)
 n=int(rng.integers(7,19));groups.append({'group':gi,'strokes':n,'angle_deg':round(float(np.degrees(angle)),3)})
 for j in range(n):
  xc=rng.uniform(0,L);c=yc+rng.normal(0,.46);span=rng.uniform(3.1,15.6);sig=rng.uniform(.086,.206)
  lean=angle+rng.uniform(-.04,.04);bend=rng.uniform(-.13,.13);ag=rng.uniform(0,tau)
  dep=bank*rng.uniform(.00068,.0028);line_bias=rng.uniform(.65,1.35);shoulder=rng.uniform(.11,.24)
  ix=np.arange(int(np.floor((xc-span*.63)/dx)),int(np.ceil((xc+span*.63)/dx)));halo=4.7*sig+span*.63*abs(lean)+abs(bend)+.14
  iy=np.arange(int(np.floor((c-halo)/dy)),int(np.ceil((c+halo)/dy)))
  xx=(ix[None,:]+.5)*dx-xc;ss=xx/(span*.5);q=np.clip(1.-ss**2,0.,1.);env=q*q*(3-2*q)
  track=c+xx*lean+bend*np.sin(ss*2.34+ag)+.03*np.sin(ss*4.2+phase);cross=((iy[:,None]+.5)*dy-track)/sig
  bed=np.exp(-.5*cross*cross);lip=np.exp(-.5*((np.abs(cross)-1.68)/.43)**2)
  loc=np.ix_(iy%H,ix%W);h[loc]+=dep*env*(-bed+shoulder*lip);pressure[loc]+=line_bias*env*bed;land[loc]+=env*lip; ridges[loc]+=env
# A very shallow developmental level, not random grain and not dirt.
long=np.sin(tau*u/L+.19*np.sin(tau*v/B));drape=np.sin(tau*v/B+.22*np.sin(tau*u/L))
h+=.00043*(.72*long+.29*drape); h-=h.mean()
du=(np.roll(h,-1,1)-np.roll(h,1,1))/(2*dx);dv=-(np.roll(h,-1,0)-np.roll(h,1,0))/(2*dy)
# 4x normal encoding gives >8-bit slope precision at true 0.25 import strength.
am=4.;n=np.dstack([-du*am,-dv*am,np.ones_like(h)]);n/=np.linalg.norm(n,axis=-1)[...,None];normal=np.rint((n*.5+.5)*255).astype('uint8')
# Tangentially compacted mould tool lay leaves discreet smoother flanks, glossier floors,
# no metallic flakes or fake ambient occlusion shadows in pigment.
if args.reference_r1: rough=.461+.009*drape+.004*long-.042*(1-np.exp(-pressure*.69))+.012*(1-np.exp(-land*.39))
else: rough=.458+.0045*drape+.002*long-.016*(1-np.exp(-pressure*.69))+.005*(1-np.exp(-land*.39))
rough=np.rint(255*np.clip(rough,0,1)).astype('uint8')
# Uniform warm neutral resin with intentionally very gentle broad batch-flow variation; no scratches or baked lighting in base color.
pigment=.75*long+.32*drape+.19*np.cos(tau*(u/L+v/B));base=np.rint(np.clip(np.array([210.,208.,196.])[None,None,:]+pigment[:,:,None]*np.array([1.07,.88,.58])[None,None,:],0,255)).astype('uint8')
peak=10e-3;code=(.5+h/(2*peak));assert 0<code.min()<code.max()<1;hm=np.rint(code*65535).astype('uint16')
pigment_output=base if args.reference_r1 or args.full_pigment_reference else np.asarray(Image.fromarray(base).resize((128,96),Image.Resampling.BOX))
fields={'TEX_URB_MouldLay_003_BaseColor':pigment_output,'TEX_URB_MouldLay_003_NormalGL':normal,'TEX_URB_MouldLay_003_Roughness':rough,'TEX_URB_MouldLay_003_Height16':hm}
pins={}
for k,data in fields.items():
 p=root/(k+'.png');Image.fromarray(data).save(p,optimize=True);pins[p.name]={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'dimensions':[data.shape[1],data.shape[0]]}
Hh=lambda b:hashlib.sha256(b).hexdigest()
def pct(ar,ps=(1,50,99)):return [float(v) for v in np.percentile(ar,ps)]
nd=normal/255.*2-1;sl=np.stack([-nd[:,:,0],-nd[:,:,1]],axis=-1)/np.maximum(nd[:,:,2:3],.0001)/am
err=np.linalg.norm(sl-np.dstack([du,dv]),axis=-1);slope=np.rad2deg(np.arctan(np.hypot(du,dv)))
seams={}
for field,arr in [('height',h),('roughness',rough.astype(float))]:
 for ax in [0,1]:
  a=np.moveaxis(arr,ax,0);seams[field+('v' if ax==0 else 'u')]=float(np.abs(a[0]-a[-1]).mean()/max(1e-10,np.abs(np.diff(a,axis=0)).mean()))
test={'coverage_centers':int(sum(g['strokes'] for g in groups)),'height_mean_um':float(h.mean()*1000),'height_rms_um':float(h.std()*1000),'height_min_med_max_um':pct(h*1000,[0,50,100]),'tilt_degrees_50_95_99':pct(slope,[50,95,99]),'ridge_directional_ratio_slope_rms_v_over_u':float(np.sqrt((dv*dv).mean()/(du*du).mean())),'normal_recovery_99pct_error_deg':float(np.rad2deg(np.arctan(np.percentile(err,99)))),'effective_roughness_p1_p50_p99':pct(rough/255.),'seam_step_relative_to_interiors':seams,'half_tile_autocorr_height_x_y':[float(np.corrcoef(h.ravel(),np.roll(h,size//2,axis=ax).ravel())[0,1]) for ax,size in [(1,W),(0,H)]],'base_unique_colors':len(np.unique(base.reshape(-1,3),axis=0)),'nonblack_height_codes':int(np.unique(hm).size)}
r={'id':'K-PLASTIC-003','origin':'Original authored metric sample. No scan, commercial game extract, exact real compound measurement, donor or weathering overlay. Mold-tool-derived lay plus quiet bulk pigment.','optical_height_source_grid':[W,H],'roughness_variant':('held-R1' if args.reference_r1 else 'bounded-mould-transfer'),'pigment_decimation':[pigment_output.shape[1],pigment_output.shape[0]],'physical_tile_mm':[L,B],'normal_encoding_strength':am,'decode_strength':1/am,'height_mid_code':32768,'height_quantization_m_per_full_uint16':2*peak*.001,'phase':'TEX image row zero is the top. Positive UV-v points against image rows. Tangent-space OpenGL normal; 64mm per U, 48mm per V.','fields':pins,'authoring':test,'finishing_passes':groups}
args.receipt.parent.mkdir(exist_ok=True,parents=True);args.receipt.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(test))
