from pathlib import Path
import json,hashlib,concurrent.futures,subprocess
root=Path(__file__).resolve().parents[1];files=json.loads((root/'inputs/files.json').read_text());info=json.loads((root/'inputs/info.json').read_text())
assert info['authors']=={'Rob Tuytel':'All'} and info['dimensions']==[3000,3000]
def pull(role):
 d=files[role]['2k']['png'];url=d['url'];assert url.startswith('https://dl.polyhaven.org/file/ph-assets/Textures/png/2k/gravel_ground_01/') and url.endswith('_2k.png')
 name=url.rsplit('/',1)[1];dest=root/'inputs'/name
 if not dest.exists():subprocess.run(['curl','--max-time','110','--connect-timeout','15','-fsSL',url,'-o',str(dest)],check=True)
 b=dest.read_bytes();assert len(b)==d['size'] and hashlib.md5(b).hexdigest()==d['md5'],role
 return {'role':role,'file':name,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'provider_md5':d['md5'],'download':url}
with concurrent.futures.ThreadPoolExecutor(2) as p:arr=list(p.map(pull,['Diffuse','nor_gl','Rough','AO','Displacement']))
r={'source':'Poly Haven Gravel Ground 01','asset_url':'https://polyhaven.com/a/gravel_ground_01','license_url':'https://polyhaven.com/license','authors':info['authors'],'license':'CC0; original game art will use a single bounded registered region (not an extracted commercial game texture)','source_dimensions_mm':info['dimensions'],'files':arr,'limit':'No claim of physically calibrated height; native assembly verification still required.'};(root/'evidence/source-intake.json').write_text(json.dumps(r,indent=2)+'\n');print('verified original files',len(arr),sum(i['bytes'] for i in arr))
