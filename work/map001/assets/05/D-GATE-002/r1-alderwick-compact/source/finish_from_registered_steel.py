"""Pure original dark neutral decorative coating from exact previously saved CC0 steel surface donor. Remove the real corrugation directional form before creating transferable subtle isotropic response. No source copies or new provider downloads."""
from pathlib import Path
import sys,json,hashlib,zipfile
from PIL import Image
from scipy.ndimage import gaussian_filter
import numpy as np
r,d,zp=map(lambda p:Path(p).resolve(),sys.argv[1:4]);pins={};src=json.loads((d/'author/scan-provenance.json').read_text());files=['Color','Roughness','NormalGL','Metalness','AmbientOcclusion']
with zipfile.ZipFile(zp)as z:
 assert z.testzip()is None
 for k in files:
  q=next(q for q in src['donors']if q['group']=='scan'and q['side']==0 and q['retained_source_crop'].endswith('_'+k+'.png'));f=d/q['retained_source_crop'];b=f.read_bytes();assert hashlib.sha256(b).hexdigest()==q['crop_sha256'];n=next(n for n in z.namelist()if n.endswith('/'+q['retained_source_crop']));assert z.read(n)==b;pins[k]={**q,'existing_private_source_archive':'libfile_6d9e9aceec388191bff51d2b96ef6b2d','exact_archive_member':n,'git_blob':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
N=512
def read(k,mode='L'):
 a=np.asarray(Image.open(d/pins[k]['retained_source_crop']).convert(mode),float)/255.
 # Central square-only source crop, no stretching long horizontal scan into a broad false cast crease.
 H,W=a.shape[:2];n=min(H,W);x=(W-n)//2;a=a[:,x:x+n]
 return np.asarray(Image.fromarray(np.rint(a*255).astype('uint8')).resize((N,N),Image.Resampling.BICUBIC),float)/255.
def high(v):
 if v.ndim==3:return np.stack([high(v[:,:,i])for i in range(v.shape[2])],2)
 a=v-np.median(v,axis=1,keepdims=True);a=a-np.median(a,axis=0,keepdims=True);return a-gaussian_filter(a,6.)
c=high(read('Color','RGB'));q=high(read('Roughness'));normal=high(read('NormalGL','RGB')[:,:,:2]*2-1.);metal=read('Metalness');ao=high(read('AmbientOcclusion'))
B=np.clip(np.array([.274,.294,.286])+c*.54+gaussian_filter(c,1.1)*.21,.12,.46);R=np.clip(.70+.60*q,.47,.88);xy=normal*.43;v=np.dstack([xy,np.sqrt(1.-np.minimum(.6,np.sum(xy*xy,axis=2)))]);v/=np.sqrt(np.sum(v*v,axis=2,keepdims=True));M=np.clip(.66+.22*high(metal),.51,.85);AO=np.clip(.965+.47*ao,.82,1.)
p=r/'production/finish';outs={}
for k,a in [('Base',B),('Rough',R),('Normal',v*.5+.5),('Metal',M),('AO',AO)]:
 f=p/('Alderwick_'+k+('.jpg'if k=='Base'else'.png'));im=Image.fromarray(np.rint(np.clip(a,0,1)*255).astype('uint8'));im.save(f,quality=95,subsampling=0,optimize=True) if k=='Base'else im.save(f,optimize=True);outs[f.name]={'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'bytes':f.stat().st_size}
j={'scope':'Exact real retained ambientCG CorrugatedSteel009 photogrammetry used as bounded residual, not capture of this specific original object, and no real security/structural design. Square crop plus two-axis detrend avoids wrapping visible directional stripes around curved arch. Original created geometry, source stock not duplicated.','existing_exact_source_archive_sha256':hashlib.sha256(zp.read_bytes()).hexdigest(),'pins':pins,'actual_unique_maps':outs,'residual_std_before_scale':normal.std(axis=(0,1)).tolist()};(r/'evidence/finish-provenance.json').write_text(json.dumps(j,indent=2)+'\n');print([(k,x['bytes'])for k,x in outs.items()])
