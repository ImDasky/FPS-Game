"""Idra original dyed 2-over-2 hopsack cushioning. Repeat exactly 66 mm with 88 warp and 84 weft yarns. No downloaded/generated photographic image and no claim this is a scan."""
from pathlib import Path
import json,hashlib
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parents[1];D=R/'production/Map001/Props/C-CHAIR-003/textures';D.mkdir(exist_ok=True,parents=True)
N=1024;Y,X=np.mgrid[0:N,0:N];U=(X+.5)/N;V=(Y+.5)/N;t=2*np.pi
# Slight set variation repeats with the fabric; no speckle/no independent per-pixel color noise.
Xc=U*88+.057*np.sin(t*V*5+.5*np.sin(t*U*3))+.026*np.cos(t*V*14)
Yc=V*84+.047*np.cos(t*U*6+.4*np.cos(t*V*7))+.026*np.sin(t*U*16)
xi=np.floor(Xc).astype(int)%88;yi=np.floor(Yc).astype(int)%84;fx=(Xc%1.-.5);fy=(Yc%1.-.5)
warp=np.sqrt(np.maximum(0,1-(fx/.485)**2));weft=np.sqrt(np.maximum(0,1-(fy/.49)**2))
win=(((xi//2)+(yi//2))%2)==0;cw=.20*warp+np.where(win,.17,-.10)*warp;ct=.20*weft+np.where(win,-.09,.16)*weft
occ=1/(1+np.exp(-np.clip((cw-ct)*34,-36,36)));h=np.maximum(cw,ct)
# Two opposite diagonals of ply, visible only on raised yarns (exposure response remains in roughness/normal, not a baked shine).
fw=np.sin(t*(fx*2.5+Yc*.87+.10*np.sin(t*fx)))*warp
ft=np.sin(t*(fy*2.7-Xc*.77+.08*np.cos(t*fy)))*weft
h+=.017*(occ*fw+(1-occ)*ft)
Dwarp=2.1*np.sin(t*xi*9/88)+.95*np.cos(t*(V*3+xi*3/88));Dweft=2.35*np.sin(t*yi*11/84+.9)+.85*np.sin(t*(U*2+yi*3/84))
mix=np.clip(occ,0,1);al=(np.array([66.,86.,85.])[None,None,:]*mix[:,:,None]+np.array([76.,94.,91.])[None,None,:]*(1-mix[:,:,None]))
groove=1.7*np.exp(-np.maximum(h,0)*38)
al+=(mix*(Dwarp+.75*fw)+(1-mix)*(Dweft+.75*ft)-groove)[:,:,None]
rough=np.uint8(np.clip(191+mix*6.+(1-np.clip(h/.37,0,1))*9+.75*(occ*fw+(1-occ)*ft),0,255))
pix=.066/N;hmet=h*.00048;dx=(np.roll(hmet,-1,1)-np.roll(hmet,1,1))/(2*pix);dy=-(np.roll(hmet,-1,0)-np.roll(hmet,1,0))/(2*pix)
n=np.stack([-dx,-dy,np.ones_like(dx)],2);n/=np.linalg.norm(n,axis=2)[:,:,None]
for name,v in [('BaseColor',np.uint8(np.clip(al,0,255))),('NormalGL',np.uint8(np.rint(127.5+127.5*n))),('Roughness',rough)]:
 Image.fromarray(v).save(D/f'Idra_Hopsack_{name}.png',compress_level=9)
(R/'proof/original-hopsack-provenance.json').write_text(json.dumps({'origin':'Original Map001 authored slate-teal 2-over-2 upholstery weave, not a commercial texture or scan. Shared Wood092 face source remains separate.','tile_m':[.066,.066],'warp_weft_strands_per_tile':[88,84],'height_peak_to_peak_mm':float(np.ptp(hmet)*1000),'basecode_sRGB_by_channel':[al.min(axis=(0,1)).tolist(),al.max(axis=(0,1)).tolist()],'roughness_code_minmax':[int(rough.min()),int(rough.max())],'normal_max_degrees':float(np.degrees(np.arccos(n[:,:,2].min()))),'pins':{f.name:{'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}for f in sorted(D.glob('*.png'))}},indent=2)+'\n')
