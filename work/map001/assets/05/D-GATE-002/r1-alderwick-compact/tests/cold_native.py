from pathlib import Path
import json,sys,os,hashlib,shutil,subprocess
r,s,g,out=map(lambda p:Path(p).resolve(),sys.argv[1:5]);dep=json.loads((g/'source/shared-dependency-register.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def link(f,p,want=None):
 if want:assert sha(f)==want
 p.parent.mkdir(exist_ok=True,parents=True);assert not p.exists();os.link(f,p)
for i,a in enumerate(['one','independent/second/host']):
 h=out/a;h.mkdir(parents=True,exist_ok=True);(h/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Actual Alderwick route stock"\n[physics]\ncommon/physics_ticks_per_second=60\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 for n0,p in dep['actual_stock_existing_retained_source_capsule']['actual_stock_game_members'].items():link(s/n0,h/n0,p['sha256'])
 for n0,p in dep['actual_exact_stock_native_resource_pins'].items():link(s/n0,h/n0,p['sha256'])
 for n0,p in dep['actual_existing_stock_PBR_photographic_texture_pins'].items():link(s/'textures'/n0,h/'textures'/n0,p['sha256'])
 for f in (r/'production').rglob('*'):
  if f.is_file():link(f,h/'alderwick'/f.relative_to(r/'production'))
 link(r/'tests/verify_native.gd',h/'test.gd')
 for stage,args in [('import',['--import']),('runtime',['--fixed-fps','60','--script','res://test.gd'])]:
  p=h/(stage+'.log')
  with p.open('wb')as fd:ret=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(h),*args],stdout=fd,stderr=subprocess.STDOUT,timeout=150)
  log=p.read_text();shutil.copyfile(p,r/f'evidence/host-{i+1}-{stage}.log');print(stage,ret.returncode,log[-300:],flush=True);assert ret.returncode==0 and 'ERROR:'not in log
 j=json.loads((h/'alderwick-native.json').read_text());assert j['status']=='PASS';shutil.copyfile(h/'alderwick-native.json',r/f'evidence/host-{i+1}.json');print(j,flush=True)
