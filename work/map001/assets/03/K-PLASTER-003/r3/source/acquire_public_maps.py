#!/usr/bin/env python3
from pathlib import Path
import sys,json,hashlib,urllib.request,concurrent.futures
d=Path(sys.argv[1]).resolve();res=sys.argv[2];f=json.loads((d/'provider/files.json').read_text());rows={}
def one(k):
 v=f[k][res]['png'];u=v['url'];assert u.startswith('https://dl.polyhaven.org/file/ph-assets/Textures/png/'+res+'/grey_plaster_03/')
 p=d/'provider'/Path(u).name
 if p.is_file():b=p.read_bytes()
 else:
  with urllib.request.urlopen(u,timeout=60) as r:b=r.read()
 assert len(b)==v['size'] and hashlib.md5(b).hexdigest()==v['md5'],k
 p.write_bytes(b);return (k,{'filename':p.name,'bytes':len(b),'provider_md5':v['md5'],'sha256':hashlib.sha256(b).hexdigest(),'canonical_source':u})
for kv in concurrent.futures.ThreadPoolExecutor(max_workers=3).map(one,['AO','Diffuse','Displacement','Rough','nor_gl']):rows[kv[0]]=kv[1]
(d/'evidence'/('input-pins-'+res+'.json')).write_text(json.dumps({'id':'K-PLASTER-003 R3 source grain candidate','candidate_only':True,'source_title':'Grey Plaster 03','creator':'Rob Tuytel','license':'CC0','official_asset_page':'https://polyhaven.com/a/grey_plaster_03','asset_service_metadata':'https://api.polyhaven.com/info/grey_plaster_03','physical_size_mm':[1000,1000],'reuses_any_existing_Map001_PBR_set_as_new_slot':False,'slots_counted':0,'files':rows},indent=2)+'\n')
print('verified',len(rows),sum(x['bytes'] for x in rows.values()))
