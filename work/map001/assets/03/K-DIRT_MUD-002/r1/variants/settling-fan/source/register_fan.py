"""Preserve a true four-channel (+dip from ORM) decorative sediment source, sized to the valid 570 x 970 mm urban rain-bed aperture. Do not overwrite D-SIDEWALK-005 or claim a sampled real municipality."""
from pathlib import Path
import struct,urllib.request,hashlib,json,subprocess,tempfile,zlib
from PIL import Image
import numpy as np
r=Path(__file__).resolve().parents[1];d=r/'provider/dirt_floor';D=r/'provider/registered';D.mkdir(exist_ok=True)
j=json.loads((d/'inventory.json').read_text());meta=json.loads((d/'meta.json').read_text());assert max(abs(s-2070.) for s in meta['dimensions'])<.001
# Source origin chosen away from conspicuous small debris: under 29% of whole stock copied, no repeats or mirroring. This is an asset-specific bounded slice.
rectmm=(685,447,1255,1417);box=tuple(round(t*4096/2070)for t in rectmm);docs=[]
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
  elif col==2:
   with tempfile.TemporaryDirectory() as td:
    tmp=Path(td);dec=zlib.decompressobj()
    with target.open('rb')as png,(tmp/'filter').open('wb')as rawout:
     assert png.read(8)==b'\x89PNG\r\n\x1a\n'
     while True:
      L=struct.unpack('>I',png.read(4))[0];rt=png.read(4);body=png.read(L);crc=struct.unpack('>I',png.read(4))[0];assert zlib.crc32(rt+body)&0xffffffff==crc
      if rt==b'IDAT':rawout.write(dec.decompress(body))
      if rt==b'IEND':break
     rawout.write(dec.flush());assert dec.eof
    subprocess.run(['cc','-O2',str(r/'source/read_exact_rgb16.c'),'-o',str(tmp/'convert')],check=True);mes=subprocess.check_output([str(tmp/'convert'),str(xn),str(yn),str(tmp/'filter'),str(tmp/'exactR')],text=True).strip()
    values=np.fromfile(tmp/'exactR',dtype='>u2').reshape(yn,xn)[box[1]:box[3],box[0]:box[2]].astype('uint16');c=Image.fromarray(values);assert np.corrcoef((values[::4,::4]/257).ravel(),np.asarray(im.crop(box))[::4,::4,0].ravel())[0,1]>.995;assert len(np.unique(values))>512
   method='Raw CRC-checked 16-bit RGB words; reverse IDAT filtering, recover original red high+low bytes rather than 8-bit Pillow RGB. '+mes
  elif col==4:
   # Reuse registered exact GA16 decoder from Oriel; packaged as source dependency rather than duplicate implementation.
   raise RuntimeError('GA16 source requires explicit gray-alpha decoder binding; do NOT let Pillow reduce to 8 bit')
  else:raise RuntimeError('Unsupported native high-bit depth channel form '+str((depth,col)))
  assert c.mode=='I;16'
 else:c=im.crop(box)
 dest=D/('Fan_'+name+'.png')
 if not dest.exists() or Image.open(dest).tobytes()!=c.tobytes():c.save(dest,compress_level=5)
 sl=np.asarray(c);docs.append(dict(role=name,original_vendor_url=f['url'],original_bytes=len(raw),original_provider_md5=f['md5'],original_sha256=source_sha,actual_source_rect_px=box,cropped_wh=[c.width,c.height],original_native_mode=im.mode,original_height_encoding=('Gray16 actual distinct codes='+str(len(np.unique(sl)))if name=='Height16'else None),method=method,registered_file=str(dest.relative_to(r)),actual_registered_bytes=dest.stat().st_size,actual_registered_sha256=hashlib.sha256(dest.read_bytes()).hexdigest()));print('ASHDOWN_FAN_STOCK',name,c.size,docs[-1]['actual_registered_bytes'],flush=True)
leaf={'asset':'K-DIRT_MUD-002 Ashdown | bounded compact rain-bed sediment after a shallow flood recedes','same_slot_not_treepit_duplicate':'New, original material study for the optional decorative earth insert. Distinct, genuinely non-cloned source from eye-candy.xyz / Poly Haven, CC0. Independent second stock, not blurred first donor or generated color noise. D-SIDEWALK-005 uses different Brown Mud source by Rob Tuytel. Not K-DIRT_MUD-001 utility dirt, not asphalt with a painted puddle, not a forest floor, not gameplay collision.','photographic_provenance':'https://polyhaven.com/a/dirt_floor; https://polyhaven.com/license','source_dimension_mm':[2070,2070],'registered_interval_mm':rectmm,'derived_plan_size_mm':[570,970],'files':docs}
(r/'evidence/sediment-fan-secondary-stock.json').write_text(json.dumps(leaf,indent=2)+'\n')
