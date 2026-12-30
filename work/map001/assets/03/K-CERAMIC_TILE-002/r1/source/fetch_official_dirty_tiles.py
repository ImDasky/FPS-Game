from pathlib import Path
import json,urllib.request as req,hashlib
from concurrent.futures import ThreadPoolExecutor
r=Path(__file__).resolve().parents[1];c=json.loads((r/'official/dirty_tiles-catalog.json').read_text()); info=json.loads((r/'official/dirty_tiles-info.json').read_text()); assert info['category']=='Ceramic/Quarry & Unglazed'; assert info['authors']['Matterfield']=='Photography';
def get(k,fmt):
 v=c[k]['2k'][fmt];url=v['url'];assert url.startswith('https://dl.polyhaven.org/file/ph-assets/Textures/');p=r/'production'/url.split('/')[-1]
 if not p.exists():
  with req.urlopen(req.Request(url,headers={'User-Agent':'Map001-original-photographic-stock/1.0'}),timeout=100)as g,p.with_suffix('.part').open('wb')as dst:
   while b:=g.read(262144):dst.write(b)
  p.with_suffix('.part').rename(p)
 raw=p.read_bytes();assert len(raw)==v['size']and hashlib.md5(raw).hexdigest()==v['md5'];return k,{'role':k,'url':url,'file':p.name,'bytes':len(raw),'official_md5':v['md5'],'sha256':hashlib.sha256(raw).hexdigest(),'resolution':'2k'}
with ThreadPoolExecutor(4)as e:
 ret=dict(f.result()for f in [e.submit(get,k,fmt)for k,fmt in [('Diffuse','jpg'),('nor_gl','jpg'),('arm','jpg'),('Displacement','png')]])
(r/'evidence/official-photography.json').write_text(json.dumps({'source':'Dirty Tiles','author':'Matterfield (Photography), Jenelle van Heerden (Processing) / Poly Haven','license':'CC0 https://polyhaven.com/license','canonical_provider':'https://polyhaven.com/a/dirty_tiles','official_category':'Ceramic/Quarry & Unglazed','source_size_m':[2.26,2.26],'source_use':'Genuine registered reddish-brown low-sheen unglazed quarry ceramic service floor photogrammetry input. Provider confirms actual photography and unglazed category; no generic recolor, real registered physical source.', 'files':ret},indent=2)+'\n');print([(k,v['bytes'],v['sha256'][:12])for k,v in ret.items()],flush=True)
