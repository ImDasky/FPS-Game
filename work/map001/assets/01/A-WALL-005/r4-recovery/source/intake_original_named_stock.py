"""New R4 stock intake from the ORIGINAL NAMED PH supplier, NOT recovery of the historical R3b four derived
atlas bytes. Worn Tile Floor captured by Dimitrios Savva. https://polyhaven.com/a/worn_tile_floor
The old source report names 8K diffuse/roughness and 4K normal/AO; an additional 2K registered displacement
is used for the new native body. Specific channel encodings are recorded here; no claim of historic JPEG identity."""
from pathlib import Path
import sys,json,hashlib,shutil,urllib.request,concurrent.futures
from PIL import Image
r=Path(sys.argv[1]);off=json.loads((r/'official-files.json').read_text());meta=json.loads((r/'official-info.json').read_text());assert meta['dimensions']==[2000,2000]
req=[('Diffuse','8k','jpg'),('Rough','8k','jpg'),('nor_gl','4k','jpg'),('AO','4k','jpg'),('Displacement','2k','png')]
def fetch(t):
 ch,sz,ext=t;d=off[ch][sz][ext];assert d['url'].startswith('https://dl.polyhaven.org/file/ph-assets/Textures/');path=r/d['url'].split('/')[-1]
 if not path.is_file() or path.stat().st_size!=d['size']:
  tmp=path.with_suffix(path.suffix+'.part');hdr=urllib.request.Request(d['url'],headers={'User-Agent':'Map001 original asset authoring/1.0'})
  with urllib.request.urlopen(hdr,timeout=60) as src,tmp.open('wb') as fh:shutil.copyfileobj(src,fh)
  assert tmp.stat().st_size==d['size'];tmp.replace(path)
 b=path.read_bytes();assert len(b)==d['size'] and hashlib.md5(b).hexdigest()==d['md5'];im=Image.open(path);return {'channel':ch,'requested_resolution':sz,'format':ext,'source_file':path.name,'url':d['url'],'publisher_bytes':d['size'],'publisher_md5':d['md5'],'sha256':hashlib.sha256(b).hexdigest(),'verified_pixels':list(im.size),'mode':im.mode}
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:rows=list(ex.map(fetch,req))
(r/'underlying-photographic-source.json').write_text(json.dumps({'filename':'A-WALL-005 bottle-green faience shopfront, new R4 source','stock':'Worn Tile Floor','publisher':'Poly Haven','licence':'CC0','authors':meta['authors'],'source_page':'https://polyhaven.com/a/worn_tile_floor','licence_page':'https://polyhaven.com/license','physical_field_mm':meta['dimensions'],'scope':'same named source as R3b/F-TILE-001; new chosen stock settings, not a recovery of missing original 16-tile shader/atlas photograph. Finish hue recoloured intentionally.','primary_maps':rows},indent=2)+'\n')
print([(q['channel'],q['verified_pixels'],q['publisher_bytes']) for q in rows])
