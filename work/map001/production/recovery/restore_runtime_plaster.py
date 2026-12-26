"""Rebuild the five exact Map001 K-PLASTER-001 runtime PNGs from original CC0 source.
python restore_runtime_plaster.py PLASTER_EXACT_MANIFEST RAW_ASSET_DIR NEW_PROJECT_ROOT
Requires ffmpeg, numpy and Pillow. Never fetches, guesses a missing source or overwrites
a different existing output. Scan images remain original Poly Haven / Amal Kumar, CC0.
"""
from pathlib import Path
import hashlib,sys,subprocess,io,json,tempfile,shutil
import numpy as np
from PIL import Image
m,raw,root=map(Path,sys.argv[1:4])
with m.open() as fh:rows=json.load(fh)['files']
assert len(rows)==5 and {r['channel'] for r in rows}=={'Diffuse','nor_gl','Rough','AO','Displacement'}
sha=lambda x:hashlib.sha256(x).hexdigest()
with tempfile.TemporaryDirectory() as td:
 staged=[]
 for r in rows:
  nm=r['source_uri'].split('/')[-1];assert Path(nm).name==nm
  f=raw/nm;assert f.is_file() and f.stat().st_size==r['source_bytes'] and sha(f.read_bytes())==r['source_sha256'],('Not original provider source',nm)
  k=r['channel']
  if k in ('Diffuse','nor_gl'):
   buf=subprocess.check_output(['ffmpeg','-v','error','-threads','1','-i',str(f),'-threads','1','-f','rawvideo','-pix_fmt','rgb48be','-'])
   with Image.open(f) as check:w,h=check.size
   ar=np.frombuffer(buf,'>u2').reshape(h,w,3)
  else:ar=np.asarray(Image.open(f))
  assert ar.dtype.kind=='u' and ar.dtype.itemsize==2,(nm,'16-bit source required')
  im=Image.fromarray(ar) if k=='Displacement' else Image.fromarray(np.rint(ar.astype(np.float64)/257.).astype('uint8'))
  rel=Path(r['runtime_path']);assert rel.parts[:2]==('production','textures') and len(rel.parts)==3
  tmp=Path(td)/rel.name;im.save(tmp,'PNG',compress_level=6)
  assert tmp.stat().st_size==r['runtime_bytes'] and sha(tmp.read_bytes())==r['runtime_sha256'],('Encoding differs',k)
  dst=root/'textures'/rel.name
  if dst.exists():assert sha(dst.read_bytes())==r['runtime_sha256'],('Refusing replacement of different existing file',str(dst))
  else:staged.append((tmp,dst))
 for f,d in staged:
  d.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,d)
print('Five exact runtime PNGs verified. No original import sidecars, .blend, archive or map acceptance claimed.')
