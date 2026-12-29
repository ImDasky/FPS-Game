"""Fetch only the named CC0 photographic maps at authoritative Poly Haven URLs from its catalog, required bytes/MD5; preserve local originals uninterrupted."""
from pathlib import Path
import json,sys,urllib.request as req,hashlib
from concurrent.futures import ThreadPoolExecutor
r=Path(__file__).resolve().parents[1];c=json.loads((r/'official/catalog.json').read_text());ret={}
def get(k,fmt):
 v=c[k]['4k'][fmt];url=v['url'];assert url.startswith('https://dl.polyhaven.org/file/ph-assets/Textures/');p=r/'licensed'/url.split('/')[-1];h=hashlib.md5();h2=hashlib.sha256()
 if not p.exists():
  with req.urlopen(req.Request(url,headers={'User-Agent':'Map001-original-photographic-stock/1.0'}),timeout=85) as g,p.with_suffix('.part').open('wb')as dst:
   while b:=g.read(262144):dst.write(b)
  p.with_suffix('.part').rename(p)
 with p.open('rb')as inp:
  while b:=inp.read(262144):h.update(b);h2.update(b)
 assert p.stat().st_size==v['size'] and h.hexdigest()==v['md5'],(k,p.stat().st_size,v['size'])
 return {'role':k,'url':url,'file':p.name,'bytes':v['size'],'official_md5':v['md5'],'sha256':h2.hexdigest()}
with ThreadPoolExecutor(3)as e:
 futures=[e.submit(get,k,fmt)for k,fmt in [('Diffuse','jpg'),('nor_gl','jpg'),('arm','jpg'),('Displacement','png')]];ret={f.result()['role']:f.result() for f in futures}
(r/'evidence/official-photography-4k.json').write_text(json.dumps({'source':'Concrete Floor Worn 001','author':'Dimitrios Savva photography and Rico Cilliers processing / Poly Haven','license':'CC0, https://polyhaven.com/license','canonical_provider':'https://polyhaven.com/a/concrete_floor_worn_001','size_from_provider_mm':[3000,3000],'local_geometry':'Westmere K-CONCRETE-008 initial original candidate, no historical source equality asserted','files':ret},indent=2)+'\n');print([(k,v['bytes'],v['sha256'][:12])for k,v in ret.items()])
