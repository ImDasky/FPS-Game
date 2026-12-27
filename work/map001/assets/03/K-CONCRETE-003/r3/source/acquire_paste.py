from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import sys,json,hashlib,urllib.request
d=Path(sys.argv[1]);p=d/'provider';p.mkdir(exist_ok=True);j=json.loads((d/'source-intake/files.json').read_text());pre=json.loads((d/'evidence/source-region-preflight.json').read_text());assert pre['real']['candidate_joint_matches_min_of_4_fields_above_0p915']==0
def acquire(k):
 r=j[k]['4k']['png'];url=r['url'];name=url.rsplit('/',1)[1];assert url.startswith('https://dl.polyhaven.org/file/ph-assets/Textures/png/4k/concrete_wall_009/') and name.endswith('.png');f=p/name
 if not f.exists():
  q=urllib.request.Request(url,headers={'User-Agent':'Map001-Serrin-SourceIntake/1.0 (offline game material authoring)'})
  with urllib.request.urlopen(q,timeout=80) as inp,f.with_suffix('.download').open('xb') as out:
   while b:=inp.read(1024*1024):out.write(b)
  g=f.with_suffix('.download');assert g.stat().st_size==r['size'] and hashlib.file_digest(open(g,'rb'),'md5').hexdigest()==r['md5'],k;g.rename(f)
 assert f.stat().st_size==r['size'] and hashlib.file_digest(open(f,'rb'),'md5').hexdigest()==r['md5']
 return k,{'name':name,'bytes':f.stat().st_size,'sha256':hashlib.file_digest(open(f,'rb'),'sha256').hexdigest(),'supplier_md5':r['md5'],'url':url}
pins=dict(ThreadPoolExecutor(2).map(acquire,['Diffuse','Rough','Displacement','nor_gl','AO']))
(d/'evidence/registered-paste-4k-inputs.json').write_text(json.dumps({'id':'K-CONCRETE-003 Serrin R3 PBR candidate','public_page':pre['public_page'],'creator':pre['author'],'rights':pre['rights'],'chart_mm':pre['dimensions_mm'],'files':pins},indent=2)+'\n');print(sum(x['bytes'] for x in pins.values()),flush=True)

