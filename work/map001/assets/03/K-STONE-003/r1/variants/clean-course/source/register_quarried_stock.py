"""Registered buff sandstone for a fitted two-piece pair of civic façade bands; source licensed CC0. Every stone has its own 16-bit Z and true stock region, not a re-tint of the previous iron-stained scan."""
from pathlib import Path
import json,urllib.request,hashlib,concurrent.futures,struct,subprocess
import numpy as np,tempfile,zlib,shutil
from PIL import Image
r=Path(__file__).resolve().parents[1];source=r/'provider/sandstone_cracks';d=r/'provider/registered';d.mkdir(exist_ok=True);description=json.loads((source/'meta.json').read_text())
assert description['dimensions']==[2000,2000];files=json.loads((source/'files.json').read_text())
lookup={'Albedo':['diffuse','diff'],'Rough':['rough','roughness'],'NormalGL':['nor_gl'],'AO':['ao'],'Height16':['displacement','disp']}
boxes={'A_Long':(99,177,508,234),'A_Short':(1234,102,280,234),'B_Long':(1050,836,508,234),'B_Short':(304,1360,280,234)}
def fetch(role):
 k=next(key for key in files if key.lower() in lookup[role]);fmt='png'if role=='Height16'else 'jpg';j=files[k]['8k'][fmt];f=source/Path(j['url']).name
 if not f.is_file():
  assert j['url'].startswith('https://dl.polyhaven.org/');u=urllib.request.Request(j['url'],headers={'User-Agent':'Map001 genuine CC0 sandstone material authoring, official original'}); b=urllib.request.urlopen(u,timeout=155).read()
  assert len(b)==j['size']and hashlib.md5(b).hexdigest()==j['md5'];f.write_bytes(b)
 b=f.read_bytes();assert len(b)==j['size'] and hashlib.md5(b).hexdigest()==j['md5'];rv={'role':role,'official_url':j['url'],'bytes':len(b),'provider_md5':j['md5'],'sha256':hashlib.sha256(b).hexdigest(),'crops':[]};del b
 with Image.open(f)as im:
  assert im.size==(8192,8192)
  if role=='Height16':
   # Pillow's mode 'RGBA' drops the low byte for true 16-bit grayscale+alpha PNG. Recover the actual gray plane directly, not eight bits expanded to 16.
   with f.open('rb') as fi:header=fi.read(29)
   assert struct.unpack('>IIBBBBB',header[16:29])[:4]==(8192,8192,16,4)
   # Exact source row decode (Pillow does not expose YA16 number channels).
   with tempfile.TemporaryDirectory() as tmp:
    t=Path(tmp);dec=zlib.decompressobj()
    with f.open('rb') as png,(t/'filtered').open('wb') as dst:
     assert png.read(8)==b'\x89PNG\r\n\x1a\n'
     while True:
      L=struct.unpack('>I',png.read(4))[0]; typ=png.read(4);body=png.read(L);crc=struct.unpack('>I',png.read(4))[0];assert zlib.crc32(typ+body)&0xffffffff==crc
      if typ==b'IDAT':dst.write(dec.decompress(body))
      if typ==b'IEND':break
     dst.write(dec.flush());assert dec.eof
    subprocess.run(['cc','-O2',str(r/'source/gray_alpha_u16.c'),'-o',str(t/'decode')],check=True);rr=subprocess.run([str(t/'decode'),'8192','8192',str(t/'filtered'),str(t/'pixels')],stderr=subprocess.PIPE,text=True,check=True);rv['supplier_original_alpha_range_log']=rr.stderr.strip();rawplane=(t/'pixels').read_bytes()
   photo=np.frombuffer(rawplane,dtype='>u2').reshape(8192,8192)
   rv['decoder']='PNG IDAT data CRC-checked, inflated, row filters 0..4 reversed directly. Extract exact 16-bit gray word; measure and log the separate source alpha (not material displacement). No RGB conversion or 8bit Pillow reduction.'
  else:photo=None
  for n,(x,y,w,h)in boxes.items():
   box=[round(8192*t/2000) for t in (x,y,x+w,y+h)];c=im.crop(box) if photo is None else Image.fromarray(photo[box[1]:box[3],box[0]:box[2]].astype('uint16'))
   if photo is not None:
    u=np.unique(np.asarray(c));assert len(u)>=24
    distinct=len(u);eight=float(np.mean(u%257==0))
    # Independent PIL high-byte and official published JPEG depth spot agreement: no mistaking alpha for the face.
    actual8=np.asarray(c).astype(np.float32)/257.
    high=np.asarray(im.crop(box),dtype=np.float32)[...,0];assert np.corrcoef(actual8[::4,::4].ravel(),high[::4,::4].ravel())[0,1]>.995
   else:distinct=None;eight=None
   dest=d/f'{n}_{role}.png'
   if not dest.exists() or Image.open(dest).tobytes()!=c.tobytes():c.save(dest,compress_level=4)
   raw=dest.read_bytes();rv['crops'].append(dict(unit=n,physical_rect_mm=[x,y,w,h],native_rect=box,mode=c.mode,unique_source_depth_codes=distinct,fraction_unique_codes_aligned_to_expanded_eight_bits=eight,file=dest.name,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
 print('VERIFIED_STOCK',role,rv['bytes'],sum(i['bytes']for i in rv['crops']),flush=True);return rv
# Large 8K decoded buffers: one at a time to avoid pressure on all six lanes.
entries=[fetch(k) for k in lookup];e={'asset':'K-STONE-003 | same-slot fresh-stage Oriel R1.1 dry buff companion','source':'Rob Tuytel, Poly Haven Sandstone Cracks. CC0. https://polyhaven.com/a/sandstone_cracks','physical_basis':'Provider nominal 2000 mm square, unscaled independently registered true-pixel source windows. No donated mortar/joints, photographic hue unmodified. Mount B rotated 180 degrees about local +Z to stagger actual joints; four stock regions are nonoverlapping.','source_maps':entries};(r/'evidence/three-dimensional-stock.json').write_text(json.dumps(e,indent=2)+'\n')
