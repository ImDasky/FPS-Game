"""Acquire only the published CC0 'Metal Plate', Rob Tuytel. Pin provider content checksums. Don't silently substitute a plate photograph, generated approximation, or unreleased asset."""
from pathlib import Path
import urllib.request,hashlib,json,argparse,concurrent.futures
root=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=root/'source-stock');args=p.parse_args();base=args.out;base.mkdir(exist_ok=True,parents=True)
def get(url):
 r=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Original Map001 environment asset development. Public CC0 Poly Haven metal plate provenance.'}),timeout=65);return r.read()
def file(k):
 rec=metadata[k]['1k']['png'];url=rec['url'];assert url.startswith('https://dl.polyhaven.org/file/ph-assets/Textures/png/1k/metal_plate/'),url
 fn=base/url.rsplit('/',1)[-1];b=fn.read_bytes() if fn.exists() else get(url);assert hashlib.md5(b).hexdigest()==rec['md5']and len(b)==rec['size'];fn.write_bytes(b);return {'file':fn.name,'role':k,'source_url':url,'provider_md5':rec['md5'],'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
info=json.loads((base/'metal_plate-info.json').read_text()) if (base/'metal_plate-info.json').exists() else json.loads(get('https://api.polyhaven.com/info/metal_plate'))
assert not info.get('vault') and info['date_published']==1529475787 and info['authors']=={'Rob Tuytel':'All'} 
metadata=json.loads((base/'metal_plate-files.json').read_text())if (base/'metal_plate-files.json').exists()else json.loads(get('https://api.polyhaven.com/files/metal_plate'))
with concurrent.futures.ThreadPoolExecutor(max_workers=4)as ex:rows=list(ex.map(file,['Diffuse','arm','nor_gl','Displacement']))
(base/'metal_plate-source.json').write_text(json.dumps({'provider':'Poly Haven / Metal Plate, Rob Tuytel. CC0 original 0.5m square existing steel tread surface, not a scan of our assets.','license':'https://polyhaven.com/license','page':'https://polyhaven.com/a/metal_plate','retained_physical_size_mm':info['dimensions'],'files':rows},indent=2)+'\n')
print(rows)
