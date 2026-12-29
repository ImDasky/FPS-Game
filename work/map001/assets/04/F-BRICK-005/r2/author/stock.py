from pathlib import Path
from PIL import Image
from scipy.ndimage import gaussian_filter
import numpy as np,zipfile,io,hashlib,shutil,json,sys
p=Path(__file__).resolve().parents[1];d=p/'author/stock';r2=p.parent.parent/'F-BRICK-004/r2/author';source=p
root=Path('clutter-1229');new=root/'donor-brick/Bricks085_4K-PNG.zip';old=root/'downloads/Map001-K-BRICK-001-review.zip';assert hashlib.file_digest(open(new,'rb'),'sha256').hexdigest()=='67bfe4c68db8e9b7f788c2f57982f28759301ad3e73c3bb99b9f2a2e078d8d8a'
regions={'front':(348,521,446,546),'top':(930,658,1029,704),'bottom':(480,656,578,705),'back':(610,518,708,545),'left':(776,365,826,391),'right':(314,370,364,395)}
ch={'c':'Color','n':'NormalGL','r':'Roughness','a':'AmbientOcclusion','h':'Displacement'}
expected={'c':'a2b7b831f3e64e2882d315e6ea490027a1bee185aae60536ff59826a3d196836','n':'86038ed055a4c0709cd2fc8887046a7d96194b1d0815b8551f776a7fd72f389e','r':'85fb33c1f1d1bcc1ae7814c0baa5d258cc8b39ea8bb082655be300668c2b8021','a':'ab4454051d225e523711fc0f354b8cbf56dadde97af889d4017ea6c506f9d35f','h':'beaa3e41feeaafbf7e0b9fc757a0ad56f0ff550c9beddab3448f5f4ce12779cf'}
with zipfile.ZipFile(old)as z:inn=z.read('Bricks085_2K-PNG.zip')
assert hashlib.sha256(inn).hexdigest()=='e782057e2b779e6a128bc0a8c49a72a4362d9eeb140ee578f53a992d91f99b9f'
meta={'source':'ambientCG Bricks085 nominal 2400×1200mm genuine surface photography; official same material 4K fresh original provider ZIP compared to verified project K-BRICK-001 2K official ZIP','public_url':'https://ambientcg.com/view?id=Bricks085','download_url':'https://ambientcg.com/get?file=Bricks085_4K-PNG.zip','license':'CC0 1.0 https://docs.ambientcg.com/license/','archive_4k_sha256':'67bfe4c68db8e9b7f788c2f57982f28759301ad3e73c3bb99b9f2a2e078d8d8a','archive_2k_source_sha256':'e782057e2b779e6a128bc0a8c49a72a4362d9eeb140ee578f53a992d91f99b9f','source_channels':{},'registered_crops':{}}
for k,n in ch.items():
 with zipfile.ZipFile(new)as z:raw=z.read('Bricks085_4K-PNG_'+n+'.png')
 with zipfile.ZipFile(io.BytesIO(inn))as z:b=z.read('Bricks085_2K-PNG_'+n+'.png')
 assert hashlib.sha256(b).hexdigest()==expected[k];im=Image.open(io.BytesIO(raw));small=Image.open(io.BytesIO(b));assert im.size==(4096,2048) and small.size==(2048,1024)
 sha=hashlib.sha256(raw).hexdigest()
 corr=None
 if k=='c':
  a=np.asarray(im.resize(small.size,Image.Resampling.LANCZOS).convert('RGB')).astype(float);c=np.asarray(small.convert('RGB')).astype(float);corr=float(np.corrcoef(a.ravel(),c.ravel())[0,1]);assert corr>.97
 meta['source_channels'][k]={'original_4k_sha256':sha,'4k_bytes':len(raw),'verified_project_2k_sha256':expected[k],'same_scan_full_surface_colour_correlation':corr}
 for f,box in regions.items():
  box4=tuple(i*2 for i in box);q=d/(f+'_'+k+'.png');im.crop(box4).save(q);meta['registered_crops'][q.name]={'crop_4k_xyxy':box4,'sha256':hashlib.sha256(q.read_bytes()).hexdigest(),'source_channel':n}
for q in (r2/'stock').glob('*.png'):
 f=d/('grain_'+q.name);shutil.copy2(q,f);meta['registered_crops'][f.name]={'source':'Exact Poly Haven Sandstone Cracks CC0 original mineral grain crop (not a clay specimen scan), retained actual photo body from Wyndley donor','sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
shutil.copy2(r2/'secondary-scan-provenance.json',p/'author/mineral-grain-original.json')
(p/'author/scan-provenance.json').write_text(json.dumps(meta,indent=2)+'\n');print('4K scan correlation',meta['source_channels']['c']['same_scan_full_surface_colour_correlation'])
