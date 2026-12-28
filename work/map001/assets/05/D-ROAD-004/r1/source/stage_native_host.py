"""Cold native fixture stager. Uses only actual registered source material files, with no project imports taken from a cache."""
from pathlib import Path
import json,shutil,argparse,hashlib
def main():
 ap=argparse.ArgumentParser()
 for k in ['foundation','src','host','zinc-material','zinc']:ap.add_argument('--'+k,type=Path,required=True)
 a=ap.parse_args();h=a.host;p=a.src/'production';h.mkdir(exist_ok=True,parents=True)
 assert not (h/'.godot').exists(), 'Please stage a fresh destination instead of mixing imported resources.'
 def cp(s,q):q.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(s,q)
 for s in a.foundation.rglob('*'):
  if not s.is_file() or any(part.startswith('.')for part in s.relative_to(a.foundation).parts) or s.suffix in ['.uid','.import']:continue
  cp(s,h/s.relative_to(a.foundation))
 cp(a.zinc_material,h/a.zinc_material.name)
 for kind in ['BaseColor','Roughness','AO','NormalGL','Metallic']:
  q=a.zinc/('TEX_URB_Zinc_Weathered_001_'+kind+'.png');cp(q,h/'textures'/q.name)
 for q in p.rglob('*'):
  if q.is_file() and q.suffix in ['.tscn','.gd','.tres','.glb','.png']:cp(q,h/'hollis'/q.relative_to(p))
 for q in (a.src/'tests').glob('*.gd'):cp(q,h/q.name)
 print('staged',h,len([q for q in h.rglob('*')if q.is_file()]))
if __name__=='__main__':main()
