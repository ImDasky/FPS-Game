# True original source-local non-runoff warm dark matte transfer candidate; no chemical or contact diagnosis.
from pathlib import Path
import numpy as np,json,hashlib
from PIL import Image
from scipy.ndimage import gaussian_filter,label,binary_closing,distance_transform_edt
p=Path(__file__).resolve().parent;r=p.parents[4];src=r/'work/map001/assets/04/F-TWISTED_METAL-004/r2/author';out=r/'work/map001/assets/03/L-RUST_STAIN-002/draft01/native'
pins=json.loads((p/'remote-stock-exact-pins.json').read_text())
for row in pins['paths']:
 b=(r/row['path']).read_bytes();assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['sha'],row['path']
prov=json.loads((src/'scan-provenance.json').read_text())
for row in prov['rows']:
 if row['retained_source'] in ['author/stock/face0_diff.png','author/stock/face0_rough.png','author/stock/face0_arm.png']:
  assert hashlib.sha256((src.parent/row['retained_source']).read_bytes()).hexdigest()==row['crop_sha256']
a={k:np.asarray(Image.open(src/'stock'/f'face0_{k}.png'))for k in ['diff','rough','arm']}
checks=[]
def gate(k,v,o=None):checks.append({'check':k,'pass':bool(v),'observed':o})
def linear(v):return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)
def smooth(v):
 t=np.clip(v,0,1);return t*t*(3-2*t)
c=a['diff']/255.;L=c@[.2126,.7152,.0722];ch=(c[...,0]-c[...,2])/np.maximum(c[...,0]+c[...,2],.01)
dark=1-L/np.maximum(gaussian_filter(L,8),1e-9);warm=ch-gaussian_filter(ch,8)
mark=(dark>.12)&(warm>.012);labels,num=label(binary_closing(mark,iterations=1),np.ones((3,3)))
counts=np.bincount(labels.ravel());ids=np.flatnonzero(counts==4264);assert len(ids)==1
selected=labels==ids[0];yy,xx=np.where(selected);ev=np.linalg.eigvalsh(np.cov(np.stack([xx,yy])));aspect=float(np.sqrt(ev[1]/ev[0]))
gate('actual selected single coherent natural warm/dark patch distinctive non-runoff aspect',selected.sum()==4264 and [xx.min(),yy.min(),xx.max(),yy.max()]==[503,158,650,257] and 1.5<aspect<2.0,[int(selected.sum()),[int(xx.min()),int(yy.min()),int(xx.max()),int(yy.max())],aspect,float(np.median(dark[selected])),float(np.median(warm[selected]))])
# Actual source retains its photographed irregular shape and microvariation; local support from original connected component only.
dist=distance_transform_edt(~selected)
support=smooth((5.5-dist)/5.5)
alpha=support*smooth((dark-.08)/.30)*smooth((warm+.005)/.075)
raw=linear(c);ref=gaussian_filter(raw,(8,8,0))
ratio=np.clip(raw/np.maximum(ref,1e-9),0,1.)
amount=1-alpha[...,None]*(1-ratio)
rough=a['rough']/65535.;rd=alpha*(rough-gaussian_filter(rough,8))
gate('actual source exposed crop role is dielectric weathered material; no metal exposure fabricated',not a['arm'][:,:,2].any(),int(a['arm'][:,:,2].max()))
gate('actual original linear source chromatic attenuation warmer via blue greater absorption, not authored recolor',float(np.mean(ratio[selected,0]>ratio[selected,2]))>.90 and np.median(ratio[selected,2])<.35,[np.median(ratio[selected],axis=0).tolist(),float(np.mean(ratio[selected,0]>ratio[selected,2]))])
x0,y0,W,H=480,136,194,144;crop=np.s_[y0:y0+H,x0:x0+W]
rgba=np.dstack([np.rint(np.clip(amount,0,1)*255),np.where(dist<=5.5,255,0)]).astype(np.uint8)[crop]
rmap=np.rint(128+rd*255).astype(np.uint8)[crop]
active=rgba[:,:,3]>0
# Source relative measured absorption strength is premultiplied. A is support only, no double darkening.
gate('actual localized source mask exact neutral border and unchanged beyond support',active.sum()>selected.sum() and not active[[0,-1]].any() and not active[:,[0,-1]].any() and np.all(rgba[~active,:3]==255) and np.all(rmap[~active]==128),[int(active.sum()),int(rgba[:,:,:3].min()),int(rmap.min()),int(rmap.max())])
gate('actual measured spatial chromatic absorption variation not constant tint',np.unique(rgba[active,:3],axis=0).shape[0]>500 and np.any(rmap[active]<128) and np.any(rmap[active]>128),[int(np.unique(rgba[active,:3],axis=0).shape[0]),int(rmap.min()),int(rmap.max())])
gate('actual relative colour never brightens, no manufactured normal/relief/metallic change',bool((amount<=1).all() and (amount>=0).all()))
Image.fromarray(rgba).save(out/'TEX_OchreContactPatina_LinearRatioMask.png',optimize=True)
Image.fromarray(rmap).save(out/'TEX_OchreContactPatina_RoughnessDelta.png',optimize=True)
pix=1.4/8192
res={'scope':'Original photo-supported irregular non-runoff small corrosion-coloured contact-transfer candidate. Source original actual Rusty Metal03 coating. Not verified chemical iron oxide or an actual photographed transfer onto concrete. No actual installed contact, geometry deformation, dynamic material, or rendered pixel assertion. Source original metallic B exactly zero. Data relative linear per-channel attenuation and roughness delta already premultiplied; source local neutral exact.','source_ref':pins['ref'],'source_component_px':int(selected.sum()),'source_component_bbox_in_retained_crop':[503,158,650,257],'source_component_bbox_metric_m':[148*pix,100*pix],'source_crop_xyxy':[x0,y0,x0+W,y0+H],'source_extent_m':[W*pix,H*pix],'source_pixel_m':pix,'mask_active_pixels':int(active.sum()),'texture_dims':[W,H],'ratio_median_source_core':np.median(ratio[selected],axis=0).tolist(),'actual_minimum_encoded_channel_ratio':float(rgba[:,:,:3].min()/255),'actual_roughness_delta_codes':[int(rmap.min()),int(rmap.max())],'exact_data_rgba_sha256':hashlib.sha256(rgba.tobytes()).hexdigest(),'exact_rough_l8_sha256':hashlib.sha256(rmap.tobytes()).hexdigest(),'checks':checks,'passed':sum(x['pass']for x in checks),'total':len(checks)}
(p/'actual-ochre-contact-source.json').write_text(json.dumps(res,indent=2)+'\n')
print('ACTUAL SOURCE',res['passed'],res['total'],res['source_extent_m'],res['mask_active_pixels'],res['actual_minimum_encoded_channel_ratio'],res['actual_roughness_delta_codes'])
for c in checks:
 if not c['pass']:print('FAIL',c)
raise SystemExit(0 if res['passed']==res['total']else 1)
