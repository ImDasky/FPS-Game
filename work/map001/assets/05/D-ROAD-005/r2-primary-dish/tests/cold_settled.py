"""Cold-run both independent native hosts using stock R4/R2 mechanisms/floors and the original, unmodified repo-pinned Relay controller; SHA pins are checked before imports. Arguments: asset folder, exact original foundation GLBs, extracted original source maps, directory with original stock scene/scripts, output folder."""
from pathlib import Path
import struct,sys,subprocess,shutil,json,os,hashlib
a,r2,foundation,imgs,stock,out=map(Path,sys.argv[1:7]);(a/'evidence').mkdir(exist_ok=True);sha=lambda b:hashlib.sha256(b).hexdigest();blob=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\x00'+b).hexdigest()
pins=json.loads((a/'tests/native-input-pins.json').read_text())
for n,d in pins.items():assert blob((stock/n).read_bytes())==d,n
def cp(f,q):q.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(f,q)
for i,name in enumerate(['short-host','deeply/independent/second-host']):
 h=out/name;h.mkdir(exist_ok=True,parents=True);(h/'wickmarsh').mkdir(exist_ok=True);(h/'textures').mkdir(exist_ok=True);(h/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Map001 Wickmarsh approved stock host"\nconfig/features=PackedStringArray("4.8", "GL Compatibility")\n[physics]\ncommon/physics_ticks_per_second=60\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 for f in (a/'production').glob('*'):
  if f.is_file() and f.suffix in ('.glb','.gd','.json','.tscn','.tres'):cp(f,h/'wickmarsh'/f.name)
 for f in (r2/'production').glob('*'):
  if f.is_file():cp(f,h/'wickmarsh-settled'/f.name)
 for f in foundation.glob('*.glb'):cp(f,h/f.name)
 for n in pins:cp(stock/n,h/n)
 for f in imgs.glob('*.png'):
  if not f.name.startswith(('TEX_URB_Concrete','Asphalt033')):continue
  dst=h/'textures'/f.name
  if not dst.exists():os.link(f,dst)
 cp(r2/'tests/verify_wickmarsh_settled.gd',h/'test.gd')
 for tag,args in [('import',['--import']),('native',['--fixed-fps','60','--script','res://test.gd'])]:
  r=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(h),*args],timeout=190,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);(h/(tag+'.log')).write_bytes(r.stdout)
  if r.returncode or 'ERROR:' in r.stdout.decode(errors='replace'): print(r.stdout.decode(errors='replace')[-2600:]);sys.exit(1)
 rr=json.loads((h/'wickmarsh-native-result.json').read_text());assert not rr['failures']
 cp(h/'wickmarsh-native-result.json',r2/f'evidence/native-host-{i+1}.json');print(rr['passed'],rr['source_triangles_at_import'],rr['real_controller_grounded'],rr['real_controller_ticks'])
