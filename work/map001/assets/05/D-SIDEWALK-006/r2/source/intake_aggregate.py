"""Original texture intake for D-SIDEWALK-006. Downloads the named CC0 author's four upstream sources only; validates provider sizes and checksums, then keeps one unwrapped physical crop. No synthetic copies/stretching or invented roughness maps."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import Request,urlopen
from hashlib import md5,sha256
from PIL import Image
import numpy as np, subprocess, shutil, json, os, tempfile, argparse, sys, time
STONE='pebble_embedded_pavement'
AGENT='Map001 source provenance and game material sampling, contact ImDasky/FPS-Game'
ROOT=Path(__file__).resolve().parents[1]
def dig(p):
 h=sha256()
 with p.open('rb')as f:
  while b:=f.read(1024*1024):h.update(b)
 return h.hexdigest()
def getfile(pair):
 key,d=pair;uri=d['url'];assert uri.startswith('https://dl.polyhaven.org/file/ph-assets/Textures/')and '/'+STONE+'/' in uri
 out=D/uri.split('/')[-1];tmp=out.with_suffix('.partial')
 if not out.is_file() or out.stat().st_size!=d['size'] or md5(out.read_bytes()).hexdigest()!=d['md5'] or dig(out)!=d['sha256']:
  ok=False
  for attempt in range(3):
   try:
    with urlopen(Request(uri,headers={'User-Agent':AGENT}),timeout=90)as r,tmp.open('wb')as f:shutil.copyfileobj(r,f)
    if tmp.stat().st_size!=d['size']or md5(tmp.read_bytes()).hexdigest()!=d['md5']or dig(tmp)!=d['sha256']:raise ValueError('Provider byte pin mismatch')
    tmp.replace(out);ok=True;break
   except Exception as e:
    if attempt==2:raise
    time.sleep(1)
  assert ok
 print('verified',key,out.stat().st_size,flush=True)
 return key,{'name':out.name,'sha256':dig(out),'bytes':out.stat().st_size,'source_md5':d['md5'],'url':uri}
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--donors',type=Path,default=ROOT/'source/inputs'/STONE);ap.add_argument('--output',type=Path,default=ROOT/'production/maps');args=ap.parse_args();D=args.donors;D.mkdir(parents=True,exist_ok=True);P=args.output;P.mkdir(parents=True,exist_ok=True)
 files=json.loads((ROOT/'source/registered-provider-4k.json').read_text())
 with ThreadPoolExecutor(4)as ex:pins=dict(ex.map(getfile,files.items()))
 # Single physical rectangle, no mirrored or patchwork tiling. Native UV uses top origin; OBJ authors from bottom.
 x,y,w,h=1324,1100,1752,1952
 receipts={}
 for key,src in pins.items():
  g=D/src['name']; dst=P/(key+'.png')
  if key=='aggregate-height':
   # The source provider stores identical 16-bit scalar channels. GDAL preserves all 16 bits explicitly.
   subprocess.run(['gdal_translate','-q','-of','PNG','-b','1','-srcwin',str(x),str(y),str(w),str(h),str(g),str(dst)],check=True)
  else:
   img=Image.open(g); assert img.size==(4096,4096); img.crop((x,y,x+w,y+h)).convert('RGB').save(dst,compress_level=8)
  receipts[key]={'png':dst.name,'sha256':dig(dst),'bytes':dst.stat().st_size,'mode':Image.open(dst).mode}
 height=np.asarray(Image.open(P/'aggregate-height.png'));assert height.dtype==np.uint16 and len(np.unique(height))>1024,(height.dtype,len(np.unique(height)))
 datum={'asset':'D-SIDEWALK-006','asset_title':'Contiguous exposed-aggregate inset at material scale','source_name':'Pebble Embedded Pavement','author':'Charlotte Baglioni','licence':'CC0 1.0','licence_url':'https://polyhaven.com/license','catalog':'https://polyhaven.com/a/pebble_embedded_pavement','native_width_m':1.8000000715,'original_4k_size':[4096,4096],'crop_xywh':[x,y,w,h],'metric_density_px_m':4096/1.8000000715,'crop_extent_m':[w*1.8000000715/4096,h*1.8000000715/4096],'sources':pins,'channels':receipts,'actual_height_distinct':len(np.unique(height)),'height_quantiles':np.quantile(height,[.01,.05,.50,.95,.99]).tolist(),'notes':'The original continuous donor is selected for its field of separate small flecks with coherent cement between them. The alternate stone with horizontal pale bands was considered but not used. No source file is assumed stored in Git or LFS.'}
 E=ROOT/'evidence';E.mkdir(exist_ok=True);(E/'source-and-pbr-crop.json').write_text(json.dumps(datum,indent=2)+'\n');print(datum['height_quantiles'],flush=True)
