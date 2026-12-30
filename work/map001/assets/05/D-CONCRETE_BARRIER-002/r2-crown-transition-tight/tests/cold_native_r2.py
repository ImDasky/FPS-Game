from pathlib import Path
import hashlib,sys,json,os,shutil,subprocess
r,o,s,g,out=map(lambda p:Path(p).resolve(),sys.argv[1:6]);dep=json.loads((g/'source/shared-dependency-register.json').read_text());reg=json.loads((r/'production/Brackendale-physical-register.json').read_text());p0=json.loads((r/'source/prior-pins.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def link(f,p,want=None):
 if want:assert sha(f)==want,(f,want)
 p.parent.mkdir(exist_ok=True,parents=True);assert not p.exists();os.link(f,p)
for i,a in enumerate(['one','independent/other/host']):
 h=out/a;h.mkdir(parents=True,exist_ok=True);(h/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Actual Brackendale R2 isolated route stock"\n[physics]\ncommon/physics_ticks_per_second=60\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 for n,p in dep['actual_stock_existing_retained_source_capsule']['actual_stock_game_members'].items():link(s/n,h/n,p['sha256'])
 for n,p in dep['actual_exact_stock_native_resource_pins'].items():link(s/n,h/n,p['sha256'])
 for n,p in dep['actual_existing_stock_PBR_photographic_texture_pins'].items():link(s/'textures'/n,h/'textures'/n,p['sha256'])
 for n,sh in p0['prior_exact_ordinary_reused_wrappers'].items():link(o/'production'/n,h/'brackendale'/n,sh)
 for t in ['Near','Far']:
  n='Brackendale-'+t+'.glb';link(r/'production'/n,h/'brackendale'/n,reg['actual_native_tiers'][t]['native_sha256'])
 link(r/'production/Brackendale-physical-register.json',h/'brackendale/Brackendale-physical-register.json')
 link(o/'tests/verify_native.gd',h/'test.gd')
 for stage,args in [('import',['--import']),('runtime',['--fixed-fps','60','--script','res://test.gd'])]:
  p=h/(stage+'.log')
  with p.open('wb')as fd:ret=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(h),*args],stdout=fd,stderr=subprocess.STDOUT,timeout=160)
  log=p.read_text();shutil.copyfile(p,r/f'evidence/host-{i+1}-{stage}.log');print(stage,ret.returncode,log[-250:],flush=True);assert ret.returncode==0 and 'ERROR:'not in log
 j=json.loads((h/'brackendale-native.json').read_text());assert j['status']=='PASS';shutil.copyfile(h/'brackendale-native.json',r/f'evidence/host-{i+1}.json');print(j,flush=True)
