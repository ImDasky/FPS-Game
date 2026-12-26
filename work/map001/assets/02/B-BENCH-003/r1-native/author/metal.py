"""Original cast-enamel and fastener PBR tile. A sparse mould pore and die skin, not uniform edge wear. Exactly 146mm on both roles."""
from pathlib import Path
from PIL import Image
import numpy as np,json,hashlib
from scipy.ndimage import gaussian_filter
p=Path(__file__).resolve().parents[1];d=p/'production/Map001/Props/B-BENCH-003/textures';d.mkdir(parents=True,exist_ok=True);N=512;Y,X=np.mgrid[0:N,0:N];U=(X+.5)/N;V=(Y+.5)/N;t=2*np.pi;rg=np.random.default_rng(882110)
def field(s):
 v=gaussian_filter(rg.normal(0,1,(N,N)),s,mode='wrap');return v/np.sqrt((v*v).mean())
# Coating bridges most cast pores: use shallow depressions, color variations follow binder, no generic chipped edge overlay.
h=field(1.65)*.009+field(5.5)*.0105;skin=h.copy();pits=np.zeros_like(h)
for k in range(164):
 x,y=rg.random(2)*N;rad=rg.uniform(.58,2.24);depth=rg.uniform(.014,.079);xm=int(x);ym=int(y);R=int(np.ceil(rad*3));ys=np.arange(ym-R,ym+R+1);xs=np.arange(xm-R,xm+R+1);dy,dx=np.meshgrid(ys+.5-y,xs+.5-x,indexing='ij');g=np.exp(-((dx/rad)**2+(dy/(rad*rg.uniform(.8,1.17)))**2)*1.95);pits[np.ix_(ys%N,xs%N)]+=depth*g
h-=pits
# Second role is fine tumbled zinc with sparse directional burnish; not galvanized mottling pasted on both surfaces.
hz=.0028*field(.85)+.0025*np.sin(t*(V*49+.084*np.sin(t*U*3)))+.0022*np.cos(t*(U*14+V*26))
zincbrush=np.sin(t*(V*49+.084*np.sin(t*U*3)))
small=np.clip(field(9)*.7,-1.5,1.5);color=np.empty((2*N,N,3),np.uint8);rough=np.empty((2*N,N),np.uint8);normal=np.empty_like(color)
for i,H in enumerate([h,hz]):
 sl=slice(i*N,(i+1)*N);dzx=(np.roll(H,-1,1)-np.roll(H,1,1))/(2*146/N);dzy=-(np.roll(H,-1,0)-np.roll(H,1,0))/(2*146/N);n=np.stack([-dzx,-dzy,np.ones_like(H)],2);n/=np.linalg.norm(n,axis=2)[:,:,None]
 normal[sl]=np.uint8(np.rint((n*.5+.5)*255))
 q=(small+20*skin-3.4*pits)if i==0 else (small*.47+zincbrush*.8)
 color[sl]=np.uint8(np.clip(np.array([56.,66.,60.]if i==0 else[154.,162.,158.])+q[:,:,None],0,255))
 rough[sl]=np.uint8(np.clip((146.+small*1.8+skin*240+pits*510)if i==0 else(111.+3.6*zincbrush+small),0,255))
for name,v in[('BaseColor',color),('Roughness',rough),('NormalGL',normal)]:Image.fromarray(v).save(d/f'Silvo_CastAndZinc_{name}.png',compress_level=9)
(p/'proof/original-metal-finish.json').write_text(json.dumps({'origin':'Original compact Map001 cast-bench polyurethane enamel over metal and discrete tumbled zinc detail, no download/scan/commercial source. Weathered timber uses separately pinned licensed Wood092 files.','native_repeat_metres':.146,'texture_structure':'512x1024, two 512 square registered rows; explicit two-role geometry UV flag; shade metalness independently, under opaque enamel zero, zinc .82.','cast_recesses':164,'cast_relief_minmax_mm':[float(h.min()),float(h.max())],'fastener_relief_minmax_mm':[float(hz.min()),float(hz.max())],'pins':{k.name:hashlib.sha256(k.read_bytes()).hexdigest()for k in d.glob('*.png')}},indent=2)+'\n')
