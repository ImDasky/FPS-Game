"""Original authored aged zinc R2, no scanned material claim. Distinct weather-exposure fields.
Micron-height source is physically bounded; no exaggerated zinc flake geometry.
"""
from pathlib import Path
import numpy as np,json,hashlib,struct,zlib
from PIL import Image
from scipy.ndimage import gaussian_filter,zoom
p=Path(__file__).resolve().parents[1];N=2048;x=np.arange(N,dtype=np.float32)/N;X,Y=np.meshgrid(x,x);rng=np.random.default_rng(61003)
def wrap(t):return (t+.5)%1-.5
# Finite, distinct weather-exposure zones. Their centers wrap only at the texture boundary;
# there is no interior tile or dominant sine wave. Larger patches model local aged surface,
# with varying anisotropic extents and orientations rather than identical stripes.
aging=np.zeros_like(X); events=[]
for i in range(44):
 cx,cy=rng.random(2);a=float(rng.uniform(.016,.10));b=float(a*rng.uniform(.45,.95));ang=float(rng.uniform(-.9,.9));weight=float(rng.uniform(.25,.9));dx=wrap(X-cx);dy=wrap(Y-cy);u=np.cos(ang)*dx+np.sin(ang)*dy;v=-np.sin(ang)*dx+np.cos(ang)*dy
 field=np.exp(-.5*((u/a)**2+(v/b)**2));aging+=weight*field;events.append([float(cx),float(cy),a,b,ang,weight])
aging=np.clip((aging-np.quantile(aging,.03))/(np.quantile(aging,.97)-np.quantile(aging,.03)),0,1)
# Sub-millimetre grain response: small discrete grain domains, periodic boundary only.
# Seed-driven domains simulate tiny crystallite micro response; they are not the macro weather pattern.
small=rng.uniform(-1,1,(512,512)).astype(np.float32);grain=zoom(small,4,order=1,mode='grid-wrap',grid_mode=True);grain=gaussian_filter(grain,.45,mode='wrap')
# Directional die-draw micromarks, irregular ridge positions along x and spatial modulation (not fixed stripes).
line=gaussian_filter(rng.normal(0,1,N).astype(np.float32),.85,mode='wrap');line/=max(abs(line.min()),abs(line.max()));mod=gaussian_filter(rng.normal(0,1,(64,64)).astype(np.float32),2,mode='wrap');mod=zoom(mod,32,order=1,mode='grid-wrap',grid_mode=True);mod=.28+.72*np.clip((mod-mod.min())/(mod.max()-mod.min()),0,1)
# Surface-height microns, physically small. Keep the single coherent wrinkle field subtle.
height=grain*4.2e-6+line[None,:]*mod*1.3e-6
scratch=np.zeros_like(X)
for cx,cy,l,w,theta,mag in [(.19,.25,.095,.00065,.09,1),(.73,.67,.061,.0012,-.14,.65),(.44,.83,.043,.0007,.32,.8),(.84,.18,.116,.0005,-.03,.6),(.28,.56,.034,.0007,.16,.85),(.65,.38,.066,.0008,-.22,.55)]:
 dx,dy=wrap(X-cx),wrap(Y-cy);u=np.cos(theta)*dx+np.sin(theta)*dy;v=-np.sin(theta)*dx+np.cos(theta)*dy;a=np.clip(1-(u/(l*.5))**4,0,1);scratch=np.maximum(scratch,np.exp(-.5*(v/w)**2)*a*a*mag)
height-=scratch*6e-6
# Distinct interrupted deposits: a runnel, a broad contact residue, broken drip lobes and an irregular smudge.
# Feathered coverage follows the local grain edge; no repeat of the same capsule.
deposit=np.zeros_like(X)
for cx,cy,a,b,ang,power,weight in [(.12,.72,.034,.003,.05,1.2,1.5),(.62,.14,.023,.011,-.24,2.2,1.3),(.91,.86,.040,.004,.11,1.2,1.1),(.875,.873,.009,.005,-.43,2.1,1.6),(.895,.82,.013,.004,.8,2.4,1.2),(.33,.37,.019,.007,.51,2.6,1.2)]:
 dx,dy=wrap(X-cx),wrap(Y-cy);u=np.cos(ang)*dx+np.sin(ang)*dy;v=-np.sin(ang)*dx+np.cos(ang)*dy;f=np.exp(-((np.abs(u)/a)**power+(np.abs(v)/b)**power));d=np.clip((f-.35)*weight*(1+.10*grain),0,1);deposit=np.maximum(deposit,d)
metal=1-deposit;rough=np.clip(.42+.22*aging +.035*grain+.012*line[None,:]*mod-.10*scratch,.32,.75);rough=rough*(1-deposit)+(.84-.035*grain)*deposit
base=np.stack([.40+.07*aging+.012*grain,.435+.055*aging+.011*grain,.447+.042*aging+.010*grain],axis=-1);base=base*(1-deposit[...,None])+np.array([.26,.24,.20],dtype=np.float32)*deposit[...,None];base=np.where(base<=.0031308,12.92*base,1.055*base**(1/2.4)-.055)
gx=(np.roll(height,-1,1)-np.roll(height,1,1))/(2/N);gy=(np.roll(height,-1,0)-np.roll(height,1,0))/(2/N);n=np.stack([-gx,gy,np.ones_like(gx)],axis=-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);normal=(n+1)/2
maps={'BaseColor':base,'Roughness':rough,'Metallic':metal,'NormalGL':normal,'AO':np.ones_like(height)}
for k,v in maps.items():Image.fromarray(np.uint8(np.rint(np.clip(v,0,1)*255))).save(p/'maps'/f'TEX_URB_Zinc_Weathered_001_{k}.png')
lo,hi=float(height.min()),float(height.max());Image.fromarray(np.uint16(np.rint((height-lo)/(hi-lo)*65535))).save(p/'maps/TEX_URB_Zinc_Weathered_001_HeightSource16.png')
# Editable exact high-bit normal copy. Godot runtime maps remain independently checked RGB8.
def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
a=np.uint16(np.rint(np.clip(normal,0,1)*65535)).astype('>u2');raw=b''.join(b'\x00'+row.tobytes() for row in a);png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',N,N,16,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,6))+chunk(b'IEND',b'');(p/'maps/TEX_URB_Zinc_Weathered_001_NormalGLSource16.png').write_bytes(png)
# Measure actual illumination-driving recurrence rather than claiming randomness is realism.
y=rough[::4,::4];fft=np.abs(np.fft.fft2(y-y.mean()))**2;fft[0,0]=0;flat=np.sort(fft.ravel());top_two_pairs=float(flat[-4:].sum()/fft.sum())
rec={'source':'original authored microstructure and distinct local exposure events; no photo/scan claim, prior CC0 pipeline method only','tile_m':[1,1],'resolution':N,'weather_events':events,'top_two Fourier pair share roughness':top_two_pairs,'height_exact_minmax_um':[lo*1e6,hi*1e6],'opaque_deposit_fraction_ge_half':float(np.mean(deposit>=.5)),'roughness_q05_50_95':np.quantile(rough,[.05,.5,.95]).tolist(),'normal_slope_max':float(np.max(np.sqrt(gx*gx+gy*gy))),'ao':'constant true flat material value1','source_hashes':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (p/'maps').glob('*.png')}};(p/'evidence/authorship.json').write_text(json.dumps(rec,indent=2));print('R2',top_two_pairs,rec['height_exact_minmax_um'],rec['opaque_deposit_fraction_ge_half'])
