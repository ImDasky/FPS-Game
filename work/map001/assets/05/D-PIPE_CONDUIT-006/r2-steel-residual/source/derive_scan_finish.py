"""Scoped optical finish replacement only. Authentic retained CC0 CorrugatedSteel009 B/R/N/metal/AO crop, detrended by row to exclude original corrugated macro form. No duplicate source crops in delta; no new mesh editing."""
from pathlib import Path
import sys,json,math,hashlib,zipfile
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
r,original,donor,zipfile_path=map(lambda p:Path(p).resolve(),sys.argv[1:5]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();reg=json.loads((donor/'author/scan-provenance.json').read_text());pins={};map_names=['Color','Roughness','NormalGL','Metalness','AmbientOcclusion']
with zipfile.ZipFile(zipfile_path)as z:
 assert z.testzip()is None
 for m in map_names:
  pin=next(q for q in reg['donors']if q['group']=='scan' and q['side']==0 and q['retained_source_crop'].endswith('_'+m+'.png'));f=donor/pin['retained_source_crop'];b=f.read_bytes();assert sha(f)==pin['crop_sha256'];member=next(i for i in z.namelist()if i.endswith('/'+pin['retained_source_crop']));assert z.read(member)==b;pin=dict(pin);pin.update({'repository_path':member,'git_blob':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),'existing_private_archive':'libfile_6d9e9aceec388191bff51d2b96ef6b2d','archive_member':member});pins[m]=pin
W,H=768,384
def read(m,mode='L'):
 path=donor/pins[m]['retained_source_crop'];p=np.asarray(Image.open(path).convert(mode).resize((W,H),Image.Resampling.BICUBIC),float)/255.;return p
def residual(p):
 if p.ndim==3:return np.stack([residual(p[:,:,i])for i in range(p.shape[2])],-1)
 q=p-np.median(p,axis=1,keepdims=True);return q-gaussian_filter(q,(4.0,19))
c=read('Color','RGB');rr=read('Roughness');n=read('NormalGL','RGB');mm=read('Metalness');ao=read('AmbientOcclusion');cR=residual(c);rR=residual(rr);nR=residual(n[:,:,:2]*2.-1.)
# Preserve steel donor's actual irregular longitudinal surface response, but remove its existing folded geometry signal. Actual game mesh is still untouched.
Y,X=np.mgrid[0:H,0:W];U=(X+.5)/W;V=1-(Y+.5)/H
a=.35*np.exp(-((U-.195)/.042)**2)+.30*np.exp(-((U-.61)/.045)**2)+.43*np.exp(-((U-.778)/.075)**2)+.38*np.exp(-((U-.049)/.023)**2)
shelter=.25*np.exp(-((V-.13)/.14)**2)+.30*np.exp(-((U-.22)/.13)**2-((V-.18)/.10)**2)
real_scrape=np.clip((residual(c.mean(2))-.020)*4.3,0,.56)
wear=np.clip(.07+a*(.17+.52*np.clip(real_scrape*2.8,0,1.))+real_scrape*.53-.055*shelter,0,.52)
# Increase varied reflectance without making the whole object a bright chrome tube. Dark cool gray old coating, small exposed raw ferrous-looking regions.
coal=np.array([.285,.307,.307])+.88*cR+gaussian_filter(cR,(8,28,0))*1.1+np.stack((.020*shelter,.012*shelter,-.010*shelter),2)
exposed=np.array([.59,.595,.60])+.68*cR
color=np.clip(coal*(1-wear[:,:,None])+exposed*wear[:,:,None],.14,.71)
# High-energy scratch normal response based on exact real scan residual, bounded; no oversized corrugation form in shading.
coating_scale=.52+.45*wear
xy=nR*coating_scale[:,:,None]*1.11
mag=np.minimum(.73,np.sum(xy**2,axis=2));normal=np.dstack((xy,np.sqrt(1-mag)));normal/=np.linalg.norm(normal,axis=2,keepdims=True);normal=normal*.5+.5
rough=np.clip(.74-.20*wear+.74*rR+.035*shelter,.32,.92)
metal=np.clip(.09+.89*wear+(mm-.90)*.06,.02,.75)
occl=np.clip(.965+.63*residual(ao),.80,1.)
def write(name,a,q=92):
 a=np.rint(255*np.clip(a,0,1)).astype('uint8');p=r/'production/finish'/('Hawthornfold_R2_'+name+'.png');Image.fromarray(a).save(p,optimize=True);return p
outputs=[write('Base',color),write('Rough',rough),write('Normal',normal),write('Metal',metal),write('AO',occl)]
# Quantify actual donor macro removal and normal relative to existing exact held source before and after JPG/PNG decode.
p0=original/'production/finish/Hawthornfold_Normal.jpg';prior=np.asarray(Image.open(p0).convert('RGB'),float);nr=np.asarray(Image.open(outputs[2]),float)
q={'scope':'Real licensed original existing CorrugatedSteel009 *surface* photogrammetry contributes local residual only. Detrended longitudinal macro ribs are not transferred. This is an artistic aged coat and exposed substrate blend, not a matched real product, scan of this specific object or real infrastructure material claim.','source_pins':pins,'historical_readback_archive':{'library_file_id':'libfile_6d9e9aceec388191bff51d2b96ef6b2d','bytes':zipfile_path.stat().st_size,'sha256':sha(zipfile_path)},'source_dim':[W,H],'actual_raw_normal_row_mean_max_abs':float(abs(np.median(n[:,:,:2]*2.-1.,axis=1)).max()),'actual_residual_normal_row_median_max_abs':float(abs(np.median(nR,axis=1)).max()),'prior_registered_normal_rg_std':prior[:,:,:2].std(axis=(0,1)).tolist(),'revised_registered_rg_std':nr[:,:,:2].std(axis=(0,1)).tolist(),'coating_exposure_pct_025':float(100*(wear>.25).mean()),'actual_new_roughness_percentiles':np.percentile(rough,[1,50,99]).tolist(),'actual_new_metallic_percentiles':np.percentile(metal,[1,50,99]).tolist(),'actual_unique_output':{o.name:{'sha256':sha(o),'bytes':o.stat().st_size}for o in outputs}}
(r/'evidence/source-scan-derivation.json').write_text(json.dumps(q,indent=2)+'\n');print(q['revised_registered_rg_std'],q['prior_registered_normal_rg_std'],q['actual_new_roughness_percentiles'],[(o.name,o.stat().st_size)for o in outputs])
