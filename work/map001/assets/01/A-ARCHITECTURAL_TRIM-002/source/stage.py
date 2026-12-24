"""Prepare a NEW isolated Godot cove receiver from the prior original K-PLASTER-001 review archive. No network/overwrite."""
import pathlib as pl,sys,json,zipfile,hashlib,shutil
p=pl.Path(__file__).resolve().parent; root=pl.Path(sys.argv[1]).resolve();archive=pl.Path(sys.argv[2])
lock=json.loads((p/'plaster.lock.json').read_text());assert not root.exists(),'refusing to overwrite existing host'
def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
assert sha(archive)==lock['sha256']
root.mkdir(parents=True)
with zipfile.ZipFile(archive) as z:
 for k,it in lock['files'].items():
  out=root/it['res'];out.parent.mkdir(parents=True,exist_ok=True)
  with z.open(k) as src,out.open('xb') as dst:shutil.copyfileobj(src,dst)
  assert sha(out)==it['sha256'],k
shutil.copytree(p/'native',root/'map001/architecture/A-ARCHITECTURAL_TRIM-002')
for file in ('qa.gd','dump_profile.gd'):shutil.copyfile(p/file,root/file)
shutil.copyfile(p/'project.fixture',root/'project.godot')
