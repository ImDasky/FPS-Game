"""Preserve a true four-channel (+dip from ORM) decorative sediment source, sized to the valid 570 x 970 mm urban rain-bed aperture. Do not overwrite D-SIDEWALK-005 or claim a sampled real municipality."""
from pathlib import Path
import struct,urllib.request,hashlib,json,subprocess,tempfile,zlib
from PIL import Image
import numpy as np
r=Path(__file__).resolve().parents[1];d=r/'provider/mud_cracked_dry_riverbed_002';D=r/'provider/registered';D.mkdir(exist_ok=True)
j=json.loads((d/'inventory.json').read_text());meta=json.loads((d/'meta.json').read_text());assert meta['dimensions']==[2000,2000]
# Source origin chosen away from conspicuous small debris: under 29% of whole stock copied, no repeats or mirroring. This is an asset-specific bounded slice.
rectmm=(665,290,1235,1260);box=tuple(round(t*4096/2000)for t in rectmm);docs=[]
for name,role,fmt in [('Albedo','Diffuse','jpg'),('NormalGL','nor_gl','jpg'),('ARM','arm','jpg'),('Height16','Displacement','png')]:
 f=j[role]['4k'][fmt];target=d/Path(f['url']).name
 if not target.is_file():
  assert f['url'].startswith('https://dl.polyhaven.org/');q=urllib.request.Request(f['url'],headers={'User-Agent':'Map001 original environment production; official licensed stock data'})
  data=urllib.request.urlopen(q,timeout=100).read();assert len(data)==f['size']and hashlib.md5(data).hexdigest()==f['md5'];target.write_bytes(data)
 raw=target.read_bytes();assert len(raw)==f['size']and hashlib.md5(raw).hexdigest()==f['md5'];source_sha=hashlib.sha256(raw).hexdigest()
 im=Image.open(target);assert im.size==(4096,4096)
 method='actual raster decoded then cropped, no color-space changes or resampling'
 if role=='Displacement':
  xn,yn,depth,col,*oth=struct.unpack('>IIBBBBB',raw[16:29]);assert depth==16
  if col==0:
   assert im.mode=='I;16';c=im.crop(box)
  elif col==4:
   # Reuse registered exact GA16 decoder from Oriel; packaged as source dependency rather than duplicate implementation.
   raise RuntimeError('GA16 source requires explicit gray-alpha decoder binding; do NOT let Pillow reduce to 8 bit')
  else:raise RuntimeError('Unsupported native high-bit depth channel form '+str((depth,col)))
  assert c.mode=='I;16'
 else:c=im.crop(box)
 dest=D/('Ashdown_'+name+'.png');c.save(dest,compress_level=5)
 sl=np.asarray(c);docs.append(dict(role=name,original_vendor_url=f['url'],original_bytes=len(raw),original_provider_md5=f['md5'],original_sha256=source_sha,actual_source_rect_px=box,cropped_wh=[c.width,c.height],original_native_mode=im.mode,original_height_encoding=('Gray16 actual distinct codes='+str(len(np.unique(sl)))if name=='Height16'else None),method=method,registered_file=str(dest.relative_to(r)),actual_registered_bytes=dest.stat().st_size,actual_registered_sha256=hashlib.sha256(dest.read_bytes()).hexdigest()));print('ASHDOWN_STOCK',name,c.size,docs[-1]['actual_registered_bytes'],flush=True)
leaf={'asset':'K-DIRT_MUD-002 Ashdown | bounded compact rain-bed sediment after a shallow flood recedes','same_slot_not_treepit_duplicate':'New, original material study for the optional decorative earth insert. Distinct, genuinely non-cloned source from Dimitrios Savva (photography), Dario Barresi (processing) / Poly Haven, CC0. D-SIDEWALK-005 uses different Brown Mud source by Rob Tuytel. Not K-DIRT_MUD-001 utility dirt, not asphalt with a painted puddle, not a forest floor, not gameplay collision.','photographic_provenance':'https://polyhaven.com/a/mud_cracked_dry_riverbed_002; https://polyhaven.com/license','source_dimension_mm':[2000,2000],'registered_interval_mm':rectmm,'derived_plan_size_mm':[570,970],'files':docs}
(r/'evidence/actual-registered-sediment-basis.json').write_text(json.dumps(leaf,indent=2)+'\n')
