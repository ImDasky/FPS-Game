# Original photo-supported local narrow mineral depression; no invented line or structural fracture.
from pathlib import Path
import numpy as np,json,hashlib
from PIL import Image
from scipy.ndimage import gaussian_filter,label,binary_closing,distance_transform_edt, binary_dilation
p=Path(__file__).resolve().parent;r=p.parents[4];src=r/'work/map001/assets/04/F-BRICK-005/r2/author';out=r/'work/map001/assets/03/L-WALL_CRACK-001/draft01/native'
pins=json.loads((p/'remote-stock-exact-pins.json').read_text())
for row in pins['paths']:
 b=(r/row['path']).read_bytes();assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['sha'],row['path']
prov=json.loads((src/'mineral-grain-original.json').read_text())
for k in 'carhn':
 f=src/'stock'/f'grain_coreB_{k}.png'
 assert hashlib.sha256(f.read_bytes()).hexdigest()==prov['derivative_crops'][f'coreB_{k}.png']['sha256']
a={k:np.asarray(Image.open(src/'stock'/f'grain_coreB_{k}.png'))for k in 'carhn'}
checks=[]
def gate(k,v,d=None):checks.append({'check':k,'passed':bool(v),'observed':d})
def norm(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
def linear(x):return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
h=a['h'][:,:,0].astype(float)/255.;rough=a['r'].astype(float)/65535
gate('exact source grayscale 8bit height as retained crop; no invented 16bit',np.array_equal(a['h'][:,:,0],a['h'][:,:,1]) and np.array_equal(a['h'][:,:,0],a['h'][:,:,2]) and np.all(a['h'][:,:,3]==255))
c=a['c']/255.;lum=c@[.2126,.7152,.0722];l=linear(c)@[.2126,.7152,.0722]
hd=gaussian_filter(h,6)-h;dark=1-lum/np.maximum(gaussian_filter(lum,6),1e-9)
mask=(hd>.008)&(dark>.06)
lab,count=label(binary_closing(mask,iterations=1),np.ones((3,3)))
# Frozen source component witness from actual preflight, not an authored line. It must be the reported contiguous 163-pixel shape.
sel=lab[48,249]
if sel==0:
 # deterministic identity by exact observed bbox and count, no arbitrary mask painting
 poss=[]
 for j in range(1,count+1):
  yy,xx=np.where(lab==j)
  if len(xx)==163 and [xx.min(),yy.min(),xx.max(),yy.max()]==[235,36,273,63]:poss.append(j)
 assert len(poss)==1;sel=poss[0]
component=lab==sel
yy,xx=np.where(component);ev=np.linalg.eigvalsh(np.cov(np.stack([xx,yy])));aspect=(ev[1]/ev[0])**.5;span=float(np.hypot(np.ptp(xx),np.ptp(yy)))
gate('frozen actual single connected source dark/depressed elongated feature',len(xx)==163 and [xx.min(),yy.min(),xx.max(),yy.max()]==[235,36,273,63] and aspect>8 and span>40,[int(len(xx)),[int(xx.min()),int(yy.min()),int(xx.max()),int(yy.max())],float(aspect),span,float(hd[component].max()),float(dark[component].max())])
# Source normal and height association. The original 8-bit full crop source has some invalid raw RG; no source normal map used unchanged as a runtime texture.
raw=a['n']/127.5-1;pix=2/4096
hy,hx=np.gradient(h,pix);g=np.stack([hx,hy],2);s=np.stack([-raw[:,:,0]/np.maximum(raw[:,:,2],.2),raw[:,:,1]/np.maximum(raw[:,:,2],.2)],2)
fit_box=np.s_[20:80,215:295];gg=g[fit_box];ss=s[fit_box];gain=float((gg*ss).sum()/(gg*gg).sum());cos=float((gg*ss).sum()/np.sqrt((gg*gg).sum()*(ss*ss).sum()))
gate('actual source local original height slope / original XYZ normal association; authored gain not physical survey',.035<gain<.042 and cos>.90,[gain,cos,int(np.sum((raw[:,:,:2]**2).sum(2)>1))])
# Source-coherent soft shoulder mask restricted to actual selected depression; only 3-pixel support plus derivative fringe.
dist=distance_transform_edt(~component);alpha=np.clip((3.5-dist)/3.5,0,1);alpha=gaussian_filter(alpha,.5);alpha=np.where(dist<=4,alpha,0)
# Actual measured local relative colour attenuation; never brighten stock, no 'source_color' data-domain ambiguity.
ratio=np.clip(l/np.maximum(gaussian_filter(l,6),1e-9),0,1)
amount=1-alpha*(1-ratio)
delta=alpha*(rough-gaussian_filter(rough,6))
height=-np.maximum(hd,0)*gain*alpha
# True local source high-pass depression normal, authored local height only, never edit underlying geometry. Actual slopes use physically registered pixels.
dy,dx=np.gradient(height,pix);normal=norm(np.stack([-dx,dy,np.ones_like(dx)],2))
effect=np.where(dist<=5,1.,0.)
q=np.rint((normal+1)*127.5).astype(np.uint8)
rawvalid=((2*q[:,:,:2].astype(np.int32)-255)**2).sum(2)<=255**2
gate('all derived supported normal RG physically valid, source-derived normal no arbitrary noise',rawvalid.all(),int((~rawvalid).sum()))
gate('source depression after selection is genuine nonzero downward and never raised',float(height[component].min())<-.0008 and height.max()<=0,[float(height.min()*1000),float(height.max()*1000)])
# Exact original crop extent no rescale; all effect support well inside 80x64 source pixels.
x0,y0,W,H=214,18,80,64;crop=np.s_[y0:y0+H,x0:x0+W]
d=np.stack([np.rint(amount*255),np.rint(128+delta*255),np.full_like(amount,255),np.rint(effect*255)],2).astype(np.uint8)[crop]
q=q[crop].copy()
# The neutral Q8 normal encodes closest flat; shader explicitly returns original base normal for A=0.
active=d[:,:,3]>0
gate('data source alpha, neutral border, no active colour brighten or alpha-double darkening',active.sum()>163 and not np.any(active[[0,-1],:]) and not np.any(active[:,[0,-1]]) and np.all(d[:,:,0][~active]==255) and np.all(d[:,:,1][~active]==128) and np.all(q[~active]==[128,128,255]),[int(active.sum()),int(d[:,:,0].min()),int(d[:,:,1].min()),int(d[:,:,1].max())])
gate('source component has measured variable true normal/roughness and source color roles',q[:,:,0].std()>2 and q[:,:,1].std()>2 and d[:,:,1].min()<128 and d[:,:,1].max()>128,[float(q[:,:,0].std()),float(q[:,:,1].std()),int(d[:,:,1].min()),int(d[:,:,1].max())])
for name,v in [('TEX_MineralShortFissure_Data.png',d),('TEX_MineralShortFissure_NormalGL.png',q)]:Image.fromarray(v).save(out/name,optimize=True)
res={'scope':'Exact source-local microscopic mineral depression candidate (not certified crack recognition, no structural fracture, no actual receiver geometry deformation). Existing exact original height/c/n/r/a source; local profile derived true height; original source encoded 8-bit raw height kept. No target optical/GPU claim.','source_crop_xyxy':[x0,y0,x0+W,y0+H],'dimension_px':[W,H],'pixel_m':pix,'extent_m':[W*pix,H*pix],'source_component_pixels':int(component.sum()),'source_component_span_mm':span*pix*1000,'source_gain_m':gain,'source_gain_cosine':cos,'local_height_min_mm':float(height.min()*1000),'active_pixels':int(active.sum()),'native_data_raw_sha256':hashlib.sha256(d.tobytes()).hexdigest(),'native_normal_raw_sha256':hashlib.sha256(q.tobytes()).hexdigest(),'checks':checks,'passed':sum(x['passed']for x in checks),'total':len(checks)}
(p/'actual-source-short-fissure.json').write_text(json.dumps(res,indent=2)+'\n')
print('SOURCE',res['passed'],res['total'],res['source_component_span_mm'],res['local_height_min_mm'],res['active_pixels'])
for ch in checks:
 if not ch['passed']:print('FAIL',ch)
raise SystemExit(0 if res['passed']==res['total']else 1)
