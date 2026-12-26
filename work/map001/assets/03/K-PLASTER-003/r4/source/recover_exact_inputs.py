"""Repeatable donor acquisition for Farrow: actual pinned URLs, no changing catalog dependency.
Use only the source files identified in the branch receipt; an upstream change is a hard failure."""
from pathlib import Path
import argparse, hashlib, json, urllib.request
def main():
 ap=argparse.ArgumentParser();ap.add_argument('receipt',type=Path);ap.add_argument('provider_directory',type=Path);ap.add_argument('--offline',action='store_true',help='Verify all local bytes without network; fail on missing files');a=ap.parse_args()
 slots=json.loads(a.receipt.read_text())['files'];assert set(slots)=={'AO','Diffuse','Displacement','Rough','nor_gl'}
 def validate(path,spec):
  md=hashlib.md5();sha=hashlib.sha256();size=0
  with path.open('rb') as f:
   for chunk in iter(lambda:f.read(1024*1024),b''):
    size+=len(chunk);sha.update(chunk);md.update(chunk)
  assert size==spec['bytes'] and md.hexdigest()==spec['provider_md5'] and sha.hexdigest()==spec['sha256'],path.name
 a.provider_directory.mkdir(parents=True,exist_ok=True)
 for role,spec in slots.items():
  url=spec['canonical_source'];p=a.provider_directory/spec['filename'];assert Path(spec['filename']).name==spec['filename'] and url.startswith('https://dl.polyhaven.org/file/ph-assets/Textures/png/') and url.endswith('/grey_plaster_03/'+p.name)
  if p.exists():validate(p,spec)
  else:
   assert not a.offline,('missing authorized donor',role,p.name)
   t=p.with_suffix('.download');assert not t.exists(),'unfinished separate download; inspect before overwrite'
   with urllib.request.urlopen(url,timeout=60) as r,t.open('xb') as o:
    for piece in iter(lambda:r.read(1024*1024),b''):o.write(piece)
   validate(t,spec);t.rename(p)
  print(role,spec['sha256'],spec['bytes'])
if __name__=='__main__':main()
