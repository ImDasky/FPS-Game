"""Recover the three exact reused CC0 channels; --offline verifies previously downloaded inputs."""
import argparse,hashlib,json,urllib.request
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('receipt',type=Path);ap.add_argument('provider_directory',type=Path);ap.add_argument('--offline',action='store_true');a=ap.parse_args()
rows=json.loads(a.receipt.read_text());a.provider_directory.mkdir(parents=True,exist_ok=True)
for k in ('Diffuse','Rough','AO'):
 s=rows[k];name=s['file'];url=s['source'];assert Path(name).name==name and url=='https://dl.polyhaven.org/file/ph-assets/Textures/png/2k/painted_plaster_wall/'+name;p=a.provider_directory/name
 def validate(p):
  assert p.stat().st_size==s['size'] and hashlib.sha256(p.read_bytes()).hexdigest()==s['sha256'],p.name
 if p.exists():validate(p)
 else:
  assert not a.offline,(k,'missing authorized donor');tmp=p.with_suffix('.download');assert not tmp.exists()
  with urllib.request.urlopen(url,timeout=60) as r,tmp.open('xb') as f:
   while data:=r.read(1024*1024):f.write(data)
  validate(tmp);tmp.rename(p)
 print(k,s['sha256'],s['size'])
