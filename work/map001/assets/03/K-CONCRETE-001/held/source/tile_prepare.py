from pathlib import Path
from PIL import Image
import numpy as np, json, hashlib
root=Path(__file__).resolve().parents[1]
out=root/'production'/'textures';out.mkdir(parents=True,exist_ok=True)
def hashf(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def srgb_to_linear(x):return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def linear_to_srgb(x):return np.where(x<=.0031308,12.92*x,1.055*np.maximum(x,0)**(1/2.4)-.055)
# A narrow authored seam correction. Preserve exact decoded interior pixels, source PNGs and measurement metadata.
N=2048; W=32
w=(0.5+0.5*np.cos(np.linspace(0,np.pi,W))).astype(np.float32)
roles=['BaseColor','NormalGL','Roughness','AO','HeightSource16']
info={}
for role in roles:
 p=root/'maps'/f'TEX_URB_Concrete_BoardForm_001_{role}.png'
 im=Image.open(p);original=np.array(im); lim=65535 if role=='HeightSource16' else 255
 raw=original.astype(np.float32)/lim
 if role=='BaseColor': x=srgb_to_linear(raw)
 elif role=='NormalGL': x=2*raw-1
 else:x=raw.copy()
 target=(x[:,0]+x[:,-1])/2
 extra=(None,) if x.ndim==3 else ()
 for i,k in enumerate(w):
  x[:,i]+=k*(target- x[:,0]) if False else 0 # no iterative boundary drift
 # Edge correction uses unmodified respective edge deltas, not accumulating averages.
 dxleft=target-x[:,0];dxright=target-x[:,-1]
 for i,k in enumerate(w):
  x[:,i]+=k*dxleft;x[:,-1-i]+=k*dxright
 target=(x[0]+x[-1])/2;dxtop=target-x[0];dxbottom=target-x[-1]
 for i,k in enumerate(w):
  x[i]+=k*dxtop;x[-1-i]+=k*dxbottom
 if role=='BaseColor': x=linear_to_srgb(np.clip(x,0,1))
 elif role=='NormalGL':
  x/=np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-6);x=(x+1)/2
 corrected=np.clip(np.rint(x*lim),0,lim).astype(original.dtype)
 # Re-apply unchanged original interior to ensure no unrequested alteration.
 corrected[W:-W,W:-W]=original[W:-W,W:-W]
 q=out/f'TEX_URB_Concrete_BoardForm_001_{role}.png';Image.fromarray(corrected).save(q)
 seamx=float(np.max(np.abs(corrected[:,0].astype('f8')-corrected[:,-1].astype('f8'))))
 seamy=float(np.max(np.abs(corrected[0].astype('f8')-corrected[-1].astype('f8'))))
 assert seamx<=1 and seamy<=1,(role,seamx,seamy)
 delta=corrected!=original
 if delta.ndim==3:delta=np.any(delta,axis=-1)
 info[role]={'path':str(q.relative_to(root)),'source_sha256':hashf(p),'derived_sha256':hashf(q),'mode':str(im.mode),'size':list(im.size),'seam_max_codes':[seamx,seamy],'altered_pixel_fraction':float(delta.mean()),'interior_exact':bool(np.array_equal(corrected[W:-W,W:-W],original[W:-W,W:-W]))}
 assert info[role]['altered_pixel_fraction']<=0.065
# A real grayscale zero metal input is not necessary for a uniform dielectric.
(root/'evidence'/'tile-prepare.json').write_text(json.dumps({'scope':'authored 32-pixel seam strips (~31.25 mm) per side, actual CC0 source preserved; no added noise','roles':info},indent=2))
print(json.dumps(info,indent=2))
