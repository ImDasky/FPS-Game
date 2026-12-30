"""Re-open exact currently canonical native asset bodies in isolated temporary Godot project. No project art, sources, import settings, target GPU, or gameplay changed."""
from pathlib import Path
import json,hashlib,tempfile,os,subprocess,shutil
r=Path(__file__).resolve().parent;a=r.parent
p=json.loads((r/'pinned-canonical-dependencies.json').read_text());names={'K-CONCRETE-007':'Tavernell','K-CERAMIC_TILE-002':'Bramridge','K-CONCRETE-004':'Greystone'}
with tempfile.TemporaryDirectory(prefix='map001-existing-native-material-budget-') as tmp:
 root=Path(tmp)
 for asset in p['assets']:
  dst=root/names[asset['asset']];dst.mkdir()
  for f in asset['canonical_files']:
   local=a/asset['local_dir']/Path(f['path']).name;b=local.read_bytes()
   assert hashlib.sha256(b).hexdigest()==f['sha256'] and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==f['git_blob']
   (dst/local.name).write_bytes(b)
 shutil.copyfile(r/'audit_native_budget.gd',root/'audit.gd')
 (root/'project.godot').write_text('[application]\nconfig/name="Map001 native material budget"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 env={**os.environ,**{k:str(root/'roots'/k)for k in ['XDG_DATA_HOME','XDG_CONFIG_HOME','XDG_CACHE_HOME']}}
 def run(args):
  return subprocess.run(['godot','--headless','--path',str(root),*args],env=env,text=True,capture_output=True,timeout=140)
 for _ in range(2):
  g=run(['--editor','--import','--quit']);assert g.returncode==0,(g.stdout+g.stderr)[-4000:]
 g=run(['--quit-after','180','-s','res://audit.gd']);log=g.stdout+g.stderr
 (r/'native-budget.log').write_text(log);print(log[-4000:])
 assert g.returncode==0 and (root/'native-budget.json').exists(),log
 j=json.loads((root/'native-budget.json').read_text());j['pinned_commit']=p['revision']
 assert len(j['meshes'])==48 and len(j['textures'])==12,(len(j['meshes']),len(j['textures']))
 for path,d in j['textures'].items():
  im_file=root/path.removeprefix('res://')
  # Import settings are the actual relocated authored policies; read ctex from import metadata.
  meta=(Path(str(im_file)+'.import')).read_text()
  d['source_file_bytes']=im_file.stat().st_size
  for line in meta.splitlines():
   if line.startswith('compress/mode='):d['import_compress_mode']=int(line.split('=')[1])
   if line.startswith('metadata='): pass
   if line.startswith('"vram_texture"'):d['import_vram_texture_flag']=line.endswith('true')
   if line.startswith('path="res://'):
    cache=root/line.split('"')[1].removeprefix('res://');d['ctex_disk_bytes']=cache.stat().st_size if cache.is_file()else None
 (r/'native-budget.json').write_text(json.dumps(j,indent=2)+'\n')
print('Native exact import proof complete')
