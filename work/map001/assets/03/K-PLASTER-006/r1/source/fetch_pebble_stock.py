from pathlib import Path
import json,urllib.request as req,hashlib
from concurrent.futures import ThreadPoolExecutor
r=Path(__file__).resolve().parents[1];c=json.loads((r/'official/pebble_cemented_floor-catalog.json').read_text())
def get(k,fmt):
 v=c[k]['1k'][fmt];url=v['url'];assert url.startswith('https://dl.polyhaven.org/file/ph-assets/Textures/');p=r/'production'/url.split('/')[-1]
 if not p.exists():
  with req.urlopen(req.Request(url,headers={'User-Agent':'Map001-original-photographic-stock/1.0'}),timeout=85) as g,p.with_suffix('.part').open('wb')as dst:
   while b:=g.read(262144):dst.write(b)
  p.with_suffix('.part').rename(p)
 raw=p.read_bytes();assert len(raw)==v['size'] and hashlib.md5(raw).hexdigest()==v['md5']
 return k,{'role':k,'url':url,'file':p.name,'bytes':len(raw),'official_md5':v['md5'],'sha256':hashlib.sha256(raw).hexdigest(),'resolution':'1k'}
with ThreadPoolExecutor(3)as e:
 ret=dict(f.result()for f in [e.submit(get,k,fmt)for k,fmt in [('Diffuse','jpg'),('nor_gl','jpg'),('arm','jpg'),('Displacement','png')]])
(r/'evidence/official-photography.json').write_text(json.dumps({'source':'Pebble Cemented Floor','author':'Dimitrios Savva (Photography), Dario Barresi (Processing) / Poly Haven','license':'CC0 https://polyhaven.com/license','canonical_provider':'https://polyhaven.com/a/pebble_cemented_floor','official_source_use':'Exposed aggregate cemented floor photograph, not actually an exterior plaster wall. Candidate source-authored adaptation as physically scaled wall mineral roughcast/decorative dry-dash coating; the actual licensed aggregate/cement optical distribution and source depth retained, no false wall-scan or survey claim.','size_from_provider_mm':[1560,1560],'files':ret},indent=2)+'\n');print([(k,v['bytes'],v['sha256'][:12])for k,v in ret.items()])
