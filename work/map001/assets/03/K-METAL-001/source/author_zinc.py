"""Original authored material for a fictional environment: 1m tile, not a scan or coating spec.
Fine height is micro-metre-scale; wear/deposit masks explicitly linked to visual causes.
"""
from pathlib import Path
import numpy as np,json,hashlib
from PIL import Image
p=Path(__file__).resolve().parents[1];N=2048
xx=np.arange(N,dtype=np.float32)/N;X,Y=np.meshgrid(xx,xx);tau=2*np.pi
# Rolled surface: continuous linear tool striations, phase wraps at all tile edges.
# Fine crystalline response is intentionally very weak (not large geometric spangles).
roll=(np.sin(tau*(263*X+Y))*.25+np.sin(tau*(419*X+2*Y))*.16+np.cos(tau*(709*X-Y))*.08)
crystal=(np.cos(tau*(641*X+345*Y))*.18+np.sin(tau*(467*X-559*Y))*.12+np.cos(tau*(713*X+211*Y))*.12)
height=(roll+crystal)*5e-6
# Distinct handling/scour events with explicit millimetre widths and lengths.
# Seam-safe toroidal distances. Soft ends prevent synthetic straight cuts.
def wrap(t):return (t+.5)%1-.5
scratch=np.zeros_like(X)
for cx,cy,l,w,theta in [( .19,.25,.095,.0010,.09),(.73,.67,.061,.0012,-.14),(.44,.83,.043,.0007,.32),(.84,.18,.116,.00085,-.03),(.28,.56,.034,.0007,.16),(.65,.38,.066,.0008,-.22)]:
 dx,dy=wrap(X-cx),wrap(Y-cy);along=np.cos(theta)*dx+np.sin(theta)*dy;across=-np.sin(theta)*dx+np.cos(theta)*dy
 a=np.clip(1-(along/(l*.5))**4,0,1);line=np.exp(-.5*(across/w)**2)*a*a;scratch=np.maximum(scratch,line)
height-=scratch*7e-6
# Three narrow local opaque haze streak events, distinct from metal. No random blobs; streaks run along direction, have diffuse end and a broken feathered edge.
deposit=np.zeros_like(X)
for cx,cy,l,w,theta in [( .12,.72,.069,.006,.05),(.62,.14,.042,.005,-.24),(.91,.86,.088,.007,.11)]:
 dx,dy=wrap(X-cx),wrap(Y-cy);along=np.cos(theta)*dx+np.sin(theta)*dy;across=-np.sin(theta)*dx+np.cos(theta)*dy
 a=np.clip(1-(along/(l*.5))**2,0,1);edge=1+.12*np.sin(tau*(31*X+17*Y))+.07*np.sin(tau*(53*X-29*Y));d=np.clip((1-np.abs(across)/(w*edge))*a*2.6,0,1);deposit=np.maximum(deposit,d)
# Thin oxidized metal response remains conductive; only covered opaque debris is dielectric.
metal=1-deposit
aging=(.5+.5*np.sin(tau*(7*X+3*Y))*.55+.12*np.cos(tau*(17*X-2*Y))+.06*roll);aging=np.clip(aging,0,1)
rough=np.clip(.43+.15*aging + .025*roll -.09*scratch, .32,.72);rough=rough*(1-deposit)+(.83-.04*roll)*deposit
base=np.stack([.42+.033*aging+.013*roll,.447+.035*aging+.013*roll,.45+.031*aging+.012*roll],axis=-1)
base=base*(1-deposit[...,None])+np.array([.25,.24,.20],dtype=np.float32)*deposit[...,None]
# Linear to sRGB only for base color, all other maps linear.
base=np.where(base<=.0031308,12.92*base,1.055*base**(1/2.4)-.055)
# Physically scaled height derivative; one metre tile. +Y tangent orientation consistent with prior G162 method.
gx=(np.roll(height,-1,1)-np.roll(height,1,1))/(2/N);gy=(np.roll(height,-1,0)-np.roll(height,1,0))/(2/N);norm=np.stack([-gx,gy,np.ones_like(gx)],axis=-1);norm/=np.linalg.norm(norm,axis=-1,keepdims=True)
normal=(norm+1)/2
maps={'BaseColor':base,'Roughness':rough,'Metallic':metal,'NormalGL':normal,'AO':np.ones_like(height)}
for k,v in maps.items():Image.fromarray(np.uint8(np.rint(np.clip(v,0,1)*255))).save(p/'maps'/f'TEX_URB_Zinc_Weathered_001_{k}.png')
# Authored micron height, signed range recorded, not runtime mesh displacement.
lo,hi=float(height.min()),float(height.max());Image.fromarray(np.uint16(np.rint(np.clip((height-lo)/(hi-lo),0,1)*65535))).save(p/'maps/TEX_URB_Zinc_Weathered_001_HeightSource16.png')
metrics={'source':'Original deterministic authored PBR, no third-party scan. AGA/GalvInfo visual appearance references only (not coating spec)','tile_m':[1,1],'resolution':N,'height_exact_minmax_um':[lo*1e6,hi*1e6],'opaque_deposit_fraction_ge_half':float(np.mean(deposit>=.5)),'metallic_q05_50_95':np.quantile(metal,[.05,.5,.95]).tolist(),'roughness_q05_50_95':np.quantile(rough,[.05,.5,.95]).tolist(),'normal_slope_max':float(np.max(np.sqrt(gx*gx+gy*gy))),'edge_delta_linear':{k:[float(np.mean(np.abs(v[:,0]-v[:,-1]))),float(np.mean(np.abs(v[0]-v[-1])))] for k,v in maps.items()},'ao':'constant 1: no invented self-occlusion','source_hashes':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (p/'maps').glob('*.png')}}
(p/'evidence/authorship.json').write_text(json.dumps(metrics,indent=2));print(json.dumps(metrics))
