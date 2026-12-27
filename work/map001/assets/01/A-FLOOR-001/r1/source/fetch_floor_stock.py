"""Pull only Poly Haven's documented original Rectangular Parquet source maps; confirm its official
published byte counts and checksums before accepting. Original photography Sergej Majboroda,
processing Jenelle van Heerden. https://polyhaven.com/a/rectangular_parquet https://polyhaven.com/license
The original finished wood photograph is production stock, not a fabricated image or an authored 3D asset."""
import sys,json,hashlib,concurrent.futures,urllib.request,shutil
from pathlib import Path
from PIL import Image
D=Path(sys.argv[1]);official=json.loads((D/'official-files.json').read_text());channels={'Diffuse':'jpg','nor_gl':'png','arm':'jpg','Displacement':'png'}
def fetch(item):
 ch,ext=item;d=official[ch]['2k'][ext];assert d['url'].startswith('https://dl.polyhaven.org/file/ph-assets/Textures/');p=D/d['url'].split('/')[-1]
 if not p.exists() or p.stat().st_size!=d['size']:
  temp=p.with_suffix(p.suffix+'.part')
  with urllib.request.urlopen(d['url'],timeout=45) as src, temp.open('wb') as target:shutil.copyfileobj(src,target)
  data=temp.read_bytes();assert len(data)==d['size'] and hashlib.md5(data).hexdigest()==d['md5'];temp.replace(p)
 b=p.read_bytes();assert len(b)==d['size'] and hashlib.md5(b).hexdigest()==d['md5'];im=Image.open(p);return {'channel':ch,'file':p.name,'photograph_url':d['url'],'publisher_bytes':len(b),'publisher_md5':d['md5'],'sha256':hashlib.sha256(b).hexdigest(),'actual_dimensions':list(im.size),'actual_mode':im.mode}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:rows=list(ex.map(fetch,channels.items()))
(D/'scan-provenance.json').write_text(json.dumps({'asset':'A-FLOOR-001 Rowan original modular flooring, licensed stock only','stock_id':'rectangular_parquet','creator_record':{'photography':'Sergej Majboroda','processing':'Jenelle van Heerden'},'license':'CC0','license_url':'https://polyhaven.com/license','asset_url':'https://polyhaven.com/a/rectangular_parquet','source_extent_mm':[2250,2250],'files':rows},indent=2)+'\n')
for r in rows:print(r['channel'],r['actual_dimensions'],r['actual_mode'],r['publisher_bytes'])
