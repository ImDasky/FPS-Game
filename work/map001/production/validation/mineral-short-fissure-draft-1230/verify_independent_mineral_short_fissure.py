# Independent exact source registration and numeric receiver shader domain/normal effect. Actual native mip/geometry checks separate.
from pathlib import Path
import numpy as np,json,hashlib
from PIL import Image
from scipy.ndimage import gaussian_filter,label,binary_closing,distance_transform_edt
p=Path(__file__).resolve().parent;r=p.parents[4];s=r/'work/map001/assets/04/F-BRICK-005/r2/author/stock';n=r/'work/map001/assets/03/L-WALL_CRACK-001/draft01/native';t=r/'work/map001/assets/03/K-CONCRETE-007/r1/production'
meta=json.loads((p/'actual-source-short-fissure.json').read_text())
nat=json.loads((p/'actual-native-short-fissure.json').read_text())
load=lambda f:np.asarray(Image.open(f))
d=load(n/'TEX_MineralShortFissure_Data.png')
q=load(n/'TEX_MineralShortFissure_NormalGL.png')
h=load(s/'grain_coreB_h.png')[:,:,0]/255.;c=load(s/'grain_coreB_c.png')/255.;rough=load(s/'grain_coreB_r.png')/65535.
checks=[]
def gate(k,v,d=None):checks.append({'check':k,'pass':bool(v),'observed':d})
def lin(x):return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def srgb(x):return np.where(x<=.0031308,12.92*x,1.055*np.maximum(x,0)**(1/2.4)-.055)
def norm(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
def safe_slope(x):
 mag=np.linalg.norm(x,axis=-1,keepdims=True)
 rg=x/np.maximum(1,mag/.9999)
 return rg/np.maximum(.05,np.sqrt(np.maximum(0,1-(rg**2).sum(-1,keepdims=True))))
lum=c@[.2126,.7152,.0722];hdelta=gaussian_filter(h,6)-h;dark=1-lum/np.maximum(gaussian_filter(lum,6),1e-9)
labs,_=label(binary_closing((hdelta>.008)&(dark>.06),iterations=1),np.ones((3,3)))
# Locate actual previously reported bounding witness separately, not relying on producer seed.
candidate=labs[36:64,235:274];num=np.bincount(candidate.ravel());num[0]=0;k=int(num.argmax());m=labs==k
Y,X=np.where(m)
gate('independent source witness exact 163 connected pixels and actual registered bbox',int(m.sum())==163 and (X.min(),Y.min(),X.max(),Y.max())==(235,36,273,63))
dist=distance_transform_edt(~m);a=gaussian_filter(np.clip((3.5-dist)/3.5,0,1),.5)*(dist<=4)
ll=lin(c)@[.2126,.7152,.0722];ratio=np.minimum(ll/gaussian_filter(ll,6),1.)
att=1-(1-ratio)*a;rd=(rough-gaussian_filter(rough,6))*a
rec=(slice(18,82),slice(214,294));valid=(dist[rec]<=5)
expected_rgba=np.stack([np.rint(att[rec]*255),np.rint(rd[rec]*255+128),np.full((64,80),255),np.where(valid,255,0)],-1).astype(np.uint8)
gate('independent original source data reconstruction exact all 5120 texels',np.array_equal(expected_rgba,d),hashlib.sha256(d.tobytes()).hexdigest())
# Actual source gradient and quantized added slope.
srcn=load(s/'grain_coreB_n.png')/127.5-1;hy,hx=np.gradient(h,2/4096)
grad=np.stack([hx,hy],-1)[20:80,215:295];slope=np.stack([-srcn[:,:,0]/np.maximum(.2,srcn[:,:,2]),srcn[:,:,1]/np.maximum(.2,srcn[:,:,2])],-1)[20:80,215:295]
gain=(grad*slope).sum()/(grad**2).sum();height=-np.maximum(hdelta,0)*gain*a
dy,dx=np.gradient(height,2/4096);actual_normal=norm(np.stack([-dx,dy,np.ones_like(dx)],-1))[rec]
encoded=np.rint((actual_normal+1)*127.5).astype(np.uint8)
gate('independent original source measured profile and recovered normal map exact',np.array_equal(encoded,q) and abs(gain-meta['source_gain_m'])<1e-9,float(height.min()*1000))
detail=(q[:,:,:2].astype(float)-128)/127.5;recon=norm(np.dstack([safe_slope(detail),np.ones((64,80))]))
angle=np.degrees(np.arccos(np.clip((recon*actual_normal).sum(-1),-1,1)))
gate('actual derivative shader zero-centered RG reconstruction bounded below 1.0 degree max',angle.max()<1.0,[float(np.percentile(angle,95)),float(angle.max())])
# Actual source receiver base texel values at exact registered stamp center and extent; native readback already exact.
uv=(np.stack(np.meshgrid((np.arange(80)+.5)/80,(np.arange(64)+.5)/64),-1)-.5)*np.array([.0390625,.03125])/2.1023159+np.array([.32,.278])
def sample(ch):
 arr=load(t/ch).astype(float)/255.;uvp=uv*np.array(arr.shape[:2][::-1])-0.5
 x=np.floor(uvp[:,:,0]).astype(int);y=np.floor(uvp[:,:,1]).astype(int)
 fx=(uvp[:,:,0]-x)[:,:,None];fy=(uvp[:,:,1]-y)[:,:,None]
 return (1-fy)*((1-fx)*arr[y,x]+fx*arr[y,x+1])+fy*((1-fx)*arr[y+1,x]+fx*arr[y+1,x+1])
stock=sample('TEX_Tavernell_CastPanelAlbedo.jpg')[:,:,:3]
stockn=sample('TEX_Tavernell_ResidualNormalGL.png')[:,:,:3]
stockorm=sample('TEX_Tavernell_ORM.png')[:,:,:3]
coverage=d[:,:,3]>0;amount=d[:,:,0]/255.;delta=(d[:,:,1].astype(float)-128)/255.
def apply(strength,on=True):
 act=coverage & on & (strength>0)
 a0=1+(amount-1)*strength
 linear_stock=lin(stock)
 fwd=np.where(act[...,None],linear_stock*a0[...,None],linear_stock)
 compat=np.where(act[...,None],srgb(linear_stock*a0[...,None]),stock)
 r=np.where(act,np.clip(stockorm[:,:,1]+delta*strength,0,1),stockorm[:,:,1])
 slope=safe_slope(stockn[:,:,:2]*2-1)+safe_slope(detail)*strength
 nn=np.where((act & (np.linalg.norm(detail,axis=2)>1e-6))[...,None],norm(np.dstack([slope,np.ones_like(amount)]))*.5+.5,stockn)
 return fwd,compat,r,nn
fwd,compat,rr,nn=apply(1)
gate('actual same registered receiver, compatibility/forward numeric domain parity and no brighten',np.max(abs(lin(compat)-fwd))<1e-12 and np.all(fwd<=lin(stock)+1e-12),[float((lin(compat)-fwd).max()),float(amount.min())])
gate('exact unchanged source outside measured active coverage',np.array_equal(compat[~coverage],stock[~coverage]) and np.array_equal(rr[~coverage],stockorm[:,:,1][~coverage]) and np.array_equal(nn[~coverage],stockn[~coverage]))
for strength,on in [(0,True),(1,False)]:
 f,b,rr0,n0=apply(strength,on)
 gate('actual disabled or outside-domain negative exact original sampled stock '+str((strength,on)),np.array_equal(b,stock) and np.array_equal(rr0,stockorm[:,:,1]) and np.array_equal(n0,stockn))
gate('actual active receiver standalone real change in color, variable roughness, valid finite normal',np.any(compat[coverage]<stock[coverage]) and np.any(rr[coverage]!=stockorm[:,:,1][coverage]) and np.any(nn[coverage]!=stockn[coverage]) and np.isfinite(nn).all(),[float(np.min((compat-stock)[coverage])),float(np.min((rr-stockorm[:,:,1])[coverage])),float(np.max((rr-stockorm[:,:,1])[coverage]))])
gate('actual native valid all input data/mips and UV footprint both original LODs',nat['passed']==nat['total'] and all(x['actual_samples_hit']==81 for x in nat['actual_native_metrics']))
shader=(n/'SH_MineralShortFissure_RegisteredReceiver.gdshader').read_text()
gate('actual shader source matches independent explicit branch and no double-mask premise',all(x in shader for x in ['OUTPUT_IS_SRGB','attenuation=mix(1.0,d.r,stamp_strength)','d.g*255.0-128.0','vec2(128.0))/127.5','safe_slope(detail_xy)*stamp_strength','if(domain*d.a>0.0 && stamp_strength>0.0)']))
report={'scope':'Independent source exact texture reconstruction and actual sampled receiver numeric shader controls; native proof separate. No actual shader pixels or GPU optical evidence.', 'checks':checks,'passed':sum(x['pass']for x in checks),'total':len(checks),'actual_active_source_pixels':int(coverage.sum()),'actual_source_derived_normal_error_deg_max':float(angle.max()),'actual_receiver_linear_ratio_min':float(amount.min()),'actual_rough_delta_min_max':[float(delta.min()),float(delta.max())]}
(p/'actual-independent-short-fissure.json').write_text(json.dumps(report,indent=2)+'\n')
print('INDEPENDENT',report['passed'],report['total'],report['actual_source_derived_normal_error_deg_max'],report['actual_receiver_linear_ratio_min'],report['actual_rough_delta_min_max'])
for x in checks:
 if not x['pass']:print('FAIL',x)
raise SystemExit(0 if report['passed']==report['total']else 1)
