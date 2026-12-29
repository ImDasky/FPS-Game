from pathlib import Path
import json,urllib.request as req,hashlib
from concurrent.futures import ThreadPoolExecutor
r=Path(__file__).resolve().parents[1]
c=json.loads((r/'official/road_damaged-catalog.json').read_text())
def get(k,res,fmt):
 v=c[k][res][fmt];url=v['url'];assert url.startswith('https://dl.polyhaven.org/file/ph-assets/Textures/');p=r/'production'/url.split('/')[-1]
 if not p.exists():
  with req.urlopen(req.Request(url,headers={'User-Agent':'Map001-original-photographic-stock/1.0'}),timeout=85) as g,p.with_suffix('.part').open('wb')as dst:
   while b:=g.read(262144):dst.write(b)
  p.with_suffix('.part').rename(p)
 raw=p.read_bytes();assert len(raw)==v['size'] and hashlib.md5(raw).hexdigest()==v['md5'],(k,len(raw),v['size'])
 return k,{'role':k,'url':url,'file':p.name,'bytes':v['size'],'official_md5':v['md5'],'sha256':hashlib.sha256(raw).hexdigest(),'resolution':res}
with ThreadPoolExecutor(3)as e:
 futures=[e.submit(get,*x)for x in [('Diffuse','1k','jpg'),('nor_gl','1k','jpg'),('arm','1k','jpg'),('Displacement','1k','png')]];ret=dict(f.result() for f in futures)
(r/'evidence/official-photography.json').write_text(json.dumps({'source':'Road Damaged','author':'Dimitrios Savva / Poly Haven','license':'CC0, https://polyhaven.com/license','canonical_provider':'https://polyhaven.com/a/road_damaged','size_from_provider_mm':[2200,2200],'local_geometry':'K-ASPHALT-003 original dry patched road candidate, actual road photo; no historical equality or surveyed height','files':ret},indent=2)+'\n');print([(k,v['bytes'],v['sha256'][:12])for k,v in ret.items()])
