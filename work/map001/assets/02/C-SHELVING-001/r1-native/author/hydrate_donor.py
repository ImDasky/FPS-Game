"""Restore only the three pinned original A10 members from an authorized local archive.
This helper performs no external download or Git upload. It never overwrites changed data."""
import argparse, hashlib,zipfile
from pathlib import Path
from tempfile import NamedTemporaryFile
z_pin='8d17d662a445b29937da25123e1a0954747b3637fcb534f5bea5077108dcf175'
spec={
'art/kit/industrial_storage_bay_a10/IndustrialStorageBayA10.glb':('7424a3b5078f6abfef4011405ecf16879aa1d858114335564b5481e98c350146',10118536),
'art/kit/industrial_storage_bay_a10/IndustrialStorageBayA10.tscn':('697c8c8945e87720d77ada6c3ea9f01333a305ae7e13b64b9d24fe0e912ebda5',1973),
'editable-source/IndustrialStorageBayA10-Master.blend':('4bcbe8fb3524d874f43e4642ce0141c95e0c31c8531fca0a4f80fd526aafb1c6',133681)}
p=argparse.ArgumentParser();p.add_argument('archive',type=Path);p.add_argument('project',type=Path);p.add_argument('--include-editable',action='store_true');a=p.parse_args()
if hashlib.sha256(a.archive.read_bytes()).hexdigest()!=z_pin:raise SystemExit('Archive is not the pinned private IndustrialStorageBayA10-Kit.zip')
with zipfile.ZipFile(a.archive) as z:
 for n,(sha,size) in spec.items():
  if n.startswith('editable-') and not a.include_editable: continue
  data=z.read(n)
  if len(data)!=size or hashlib.sha256(data).hexdigest()!=sha:raise ValueError('Source pin mismatch')
  out=a.project/n;out.parent.mkdir(parents=True,exist_ok=True)
  if out.exists() and out.read_bytes()!=data:raise SystemExit('Refusing to overwrite different existing '+n)
  if not out.exists():
   with NamedTemporaryFile(dir=out.parent,delete=False) as f:f.write(data)
   Path(f.name).replace(out)
  if n.startswith('editable-'):(out.parent/'.gdignore').touch()
