"""Serrin R3. Two physically distinct layers in a fixed original tile.
The dominant face is actual registered cement-rich cast skin, not smoothed pebble pigment.
The original exposed aggregate can show through only in two bounded underfilled areas.
Retain and refine actual negative timber profile; no timber RGB, procedural white noise or fake painted shadows."""
from pathlib import Path
import sys,json,hashlib,math
import numpy as np
from scipy.ndimage import map_coordinates,gaussian_filter
from PIL import Image
from read_pinned16 import load_boxes
root=Path(sys.argv[1]).resolve();basis=Path(sys.argv[2]).resolve();woodpath=Path(sys.argv[3]).resolve();p=root/'production';ev=root/'evidence';p.mkdir(exist_ok=True);ev.mkdir(exist_ok=True)
h=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
pin=json.loads((ev/'registered-paste-4k-inputs.json').read_text());prev=json.loads((ev/'source-region-preflight.json').read_text());basisdoc=json.loads((basis/'original-byte-replay.json').read_text());assert len(basisdoc['replayed_original_fields'])==5
W,H=768.,512.;nx,ny=1920,1280;mm=.4;over=38;feather=3.;D=pin['chart_mm'][0];f4=4096./D
gx=(np.arange(nx+over,dtype='f')+.5)*mm;xs=gx[:nx];ys=(np.arange(ny,dtype='f')+.5)*mm
Y,X=np.meshgrid(ys,xs,indexing='ij');O=np.load(basis/'registered-original-contributions.npz');oldshape=O['mineral'].shape
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def sample(a,y,x,mode):
 if a.ndim==2:return map_coordinates(a,[y,x],order=1,mode=mode,prefilter=False)
 return np.stack([sample(a[:,:,i],y,x,mode) for i in range(a.shape[2])],2)
def resold(key):
 a=O[key];v=sample(a,Y*(oldshape[0]/H)-.5,X*(oldshape[1]/W)-.5,'grid-wrap');return v
def stitch(a):
 t=a[:,:nx].copy();w=smooth((np.arange(over,dtype='f')+.5)/over)[None,:]
 if a.ndim==3:w=w[:,:,None]
 t[:,:over]=a[:,:over]*w+a[:,nx:nx+over]*(1-w);return t
yb=[0,118,256,363,512];regions=prev['regions'];obs=[];boxes=[];rows=[]
for i,r in enumerate(regions):
 y0,y1=yb[i:i+2];bh=y1-y0;local=(ys-y0+feather+H)%H-feather;sel=(local>=-feather-.0001)&(local<bh+feather);ix=np.flatnonzero(sel);vv=local[ix]
 weight=smooth((vv+feather)/(2*feather))*(1-smooth((vv-(bh-feather))/(2*feather)))
 ox,oy=r['chart_origin_1k_xy'];sx=ox*4+gx*f4;sy=oy*4+(vv+feather)*f4;box=(int(np.floor(sx.min())),int(np.floor(sy.min())),int(np.ceil(sx.max()))+1,int(np.ceil(sy.max()))+1);boxes.append(box)
 U,V=np.meshgrid(sx-box[0],sy-box[1]);obs.append((ix,weight,U,V));rows.append({'board':i+1,'actual_4k_bounds':list(box),'region_height_mm':bh})
ww=np.zeros(ny,'f')
for ix,weight,_,_ in obs:ww[ix]+=weight
assert abs(ww-1).max()<1e-4
R={}
for role,v in pin['files'].items():
 f=root/'provider'/v['name'];assert f.stat().st_size==v['bytes'] and h(f)==v['sha256'];parts=load_boxes(f,boxes);nch=parts[0].shape[2];arr=np.zeros((ny,nx,nch),'f')
 for (ix,weight,U,V),raw in zip(obs,parts):
  patch=stitch(sample(raw,V,U,'nearest'));arr[ix]+=patch*weight[:,None,None]
 R[role]=arr if nch>1 else arr[:,:,0];del parts,arr
wood=np.array(Image.open(woodpath),'f')/65535.;assert h(woodpath)=='b9cec6f35c1bbb3eca21d35d4ed705f1c79867de623eb3eaba0eafb66a021d98'
# Local, two-board improvement: emphasize short transverse negative changes in the actual source, no generative scratches.
cuts=[(24.,182.,62.,849.,False),(237.,405.,104.,938.,True),(461.,648.,39.,831.,False),(720.,928.,122.,956.,True)]
fibre=np.zeros((ny,nx),'f');metrics=[]
for i,(sx0,sx1,sy0,sy1,rev) in enumerate(cuts):
 ya,yz=yb[i:i+2];ix=np.where((ys>=ya)&(ys<yz))[0];vv=(ys[ix]-ya)/(yz-ya);ux=gx/W;A=np.broadcast_to((sx0+(sx1-sx0)*vv)[:,None],(len(ix),nx+over));B=np.broadcast_to((sy1+(sy0-sy1)*ux if rev else sy0+(sy1-sy0)*ux)[None,:],A.shape);ww0=stitch(sample(wood,B,A,'nearest'))
 # Fine mill-direction material image features existing in the same source, selected at their actual orientation. No wood color.
 short=gaussian_filter(ww0,sigma=(.24/mm,.48/mm),mode=('reflect','wrap'))-gaussian_filter(ww0,sigma=(2.15/mm,5.4/mm),mode=('reflect','wrap'))
 fnew=-np.clip(short/.052,-1.35,1.35)*(.205 if i in [0,2] else .060)
 mask=smooth((ys[ix]-ya)/2.3)*smooth((yz-ys[ix])/2.3);fibre[ix]=fnew*mask[:,None]
 pts=np.percentile(fnew,[5,50,95]);metrics.append({'board':i+1,'extra_negative_measured_p05_p50_p95_mm':pts.tolist(),'inverse_fiber_corr':float(np.corrcoef(short.ravel(),fnew.ravel())[0,1])})
assert min(-q['inverse_fiber_corr'] for q in metrics)>.96
# Underfill: two asymmetrically tapered lip losses, not a speckle pass on the whole material.
def ellipse(cx,cy,wx,wy,tilt=0):
 dx=(X-cx+W/2)%W-W/2;dy=(Y-cy+H/2)%H-H/2;return np.sqrt((dx/wx)**2+((dy-dx*tilt)/wy)**2)
paste=R['Displacement']; local=paste-gaussian_filter(paste,6./mm,mode='wrap')
a=(1.-smooth((ellipse(184,121,42,7.5,-.025)-.39)/.64));b=(1.-smooth((ellipse(493,361.7,31,5.2,.08)-.31)/.73))
reg=np.maximum(a,b)*np.clip(.56-.30*np.tanh(local/.015),.12,.95)
reg=np.minimum(.90,reg);cover=float((reg>.05).mean());assert .001<cover<.035,cover
# Unequal lengths, broad and then chipped, not a constant full-width light ribbon. Measurements saved.
tapers=[[(137,18,44,.88),(603,41,19,.70)],[(184,46,28,.985),(394,16,28,.64),(699,27,11,.76)],[(89,17,12,.69),(572,30,42,.92)],[(493,30,36,.99),(312,18,24,.72),(729,11,21,.69)]]
fbase=resold('fins');ratio=np.ones_like(fbase)*.76
for i,y0 in enumerate(yb[:-1]):
 dd=(Y-y0+H/2)%H-H/2;near=1-smooth((abs(dd)-2.0)/4.);gate=np.ones((1,nx),'f')
 for cx,l,r,d in tapers[i]:
  dt=(xs[None,:]-cx+W/2)%W-W/2;dist=np.where(dt<0,-dt/l,dt/r);gate*=1.-d*(1-smooth(np.clip((dist-.18)/.82,0,1)))
 ratio*=1-near+near*gate
fins=fbase*ratio*(1-.36*reg)
board=resold('board')+fibre
# Use measured source for skin pores; absolute depth is authored. Do not retain 040's coarse bump field where the paste actually covers it.
s=(paste-gaussian_filter(paste,11/mm,mode='wrap'))*.88;por=max(1e-6,float(np.percentile(local,45)-np.percentile(local,2)))
pore=np.clip((-local-.005)/(por*2.5),0,1)
skin=gaussian_filter(s-.15*pore,.47/mm,mode='wrap')
mineral=resold('mineral');z=(1-reg)*skin+reg*mineral+board+fins-.11*reg
lo,hi=-1.35,1.75;assert z.min()>lo and z.max()<hi,(z.min(),z.max())
def norm(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-6)
def to8(x):return np.uint8(np.rint(np.clip(x,0,1)*255))
def normal(a,b):return to8(norm(np.stack([-a,b,np.ones_like(a)],2))*.5+.5)
def srgb2lin(x):return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def lin2srgb(x):return np.where(x<.0031308,12.92*x,1.055*np.maximum(0,x)**(1/2.4)-.055)
base=lin2srgb((1-reg[:,:,None])*srgb2lin(R['Diffuse'])+reg[:,:,None]*srgb2lin(resold('base')))
rough=np.clip((1-reg)*R['Rough']+reg*resold('rough')-.018*resold('contact')*ratio,.30,.95);ao=np.clip((1-reg)*R['AO']+reg*resold('ao'),.53,1)
tn=R['nor_gl']*2-1;cx=-tn[:,:,0]/np.maximum(tn[:,:,2],.35);cy=tn[:,:,1]/np.maximum(tn[:,:,2],.35);cx-=gaussian_filter(cx,1.05/mm,mode='wrap');cy-=gaussian_filter(cy,1.05/mm,mode='wrap')
hx=(1-reg)*.81*cx+reg*.63*resold('slopeX');hy=(1-reg)*.81*cy+reg*.63*resold('slopeY');dzx=(np.roll(z,-1,1)-np.roll(z,1,1))/(2*mm);dzy=(np.roll(z,-1,0)-np.roll(z,1,0))/(2*mm)
def save(name,a):
 f=p/('Serrin_'+name+'.png');i=Image.fromarray(a);i.save(f,compress_level=8);return {'name':f.name,'size':list(i.size),'mode':i.mode,'bytes':f.stat().st_size,'sha256':h(f)}
res=[save('BaseColor',to8(base)),save('ORM',to8(np.stack([ao,rough,np.zeros_like(rough)],2))),save('NormalMicroGL',normal(hx,hy)),save('NormalFlatGL',normal(dzx+hx,dzy+hy)),save('Relief16',np.uint16(np.rint(np.clip((z-lo)/(hi-lo),0,1)*65535)))]
o={'id':'K-CONCRETE-003 Serrin R3 / not a new slot','status':'Source freeze before native/visual gate. No score or integration.','tile_mm':[W,H],'size_px':[nx,ny],'working_pitch_mm':mm,'captured_skin_pitch_mm':D/4096,'authored_height_encoding_mm':[lo,hi],'physical_range_percentiles_mm':np.percentile(z,[0,1,50,95,99,100]).tolist(),'registered_source_regions':rows,'aggregate_exposure_fraction_over_5pct':cover,'max_underfill_blend':float(reg.max()),'fin_max_before_after_mm':[float(fbase.max()),float(fins.max())],'additional_registered_wood_relief':metrics,'fin_tapers_x_left_right_limit':tapers,'old_source_rebuilt_exactly':basisdoc,'source_pbr_fields':pin,'files':res,'rights':'Charlotte Baglioni (Poly Haven Concrete Wall 009 CC0) and ambientCG Concrete040/Wood092 CC0; original layered shape, material registration and layout; no timber pigment or unrelated game assets.'}
(ev/'authored-fields.json').write_text(json.dumps(o,indent=2)+'\n');print('structural diagnostic',cover,o['physical_range_percentiles_mm'],metrics,flush=True)

