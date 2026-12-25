"""Copy only pinned original shelf+alcove source assets into two temporary cold Godot 4.8 hosts; do not edit those assets. No shipping game, and no native renderer claims."""
from pathlib import Path
import hashlib,subprocess,tempfile,shutil,os,json
r=Path(__file__).resolve().parents[1];maps=r.parents[1];shelf=r.parent/'O-ILIGHT-005';arch=maps/'recovery-arch';mats=maps/'recovery-materials';ev=r/'evidence';sh=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
frozen=shelf/'evidence/handoff-source.json';assert sh(frozen)=='9b5fb9e23d83c6a4a113a72cf4d3df0211ffeef220379fdf7e3751b89923d8b8'
fi=json.loads(frozen.read_text());print('frozen shelf source',sh(frozen),flush=True)
donors=json.loads((shelf/'evidence/original-peer-dependencies.json').read_text())
def peerrel(p):
 rel=p.as_posix()
 if rel.startswith('recovery-arch/A-INT-003/source/native/'):return 'assets/map001/architecture/A-INT-003/'+p.name
 if rel.startswith('recovery-arch/A-INT-003/fixture/frozen-reopen/textures/'):return 'textures/'+p.name
 if rel.startswith('recovery-arch/A-INT-003/fixture/frozen-reopen/'):return p.name
 if rel.startswith('recovery-arch/A-DOOR_FRAME-002/source/native/material/'):return '01/A-DOOR_FRAME-002/source/native/material/'+p.name
 if rel.startswith('recovery-materials/K-PAINTED_SURFACE-004/production/'):return '03/K-PAINTED_SURFACE-004/production/'+p.name
 if rel.startswith('recovery-materials/K-PLASTIC-003/production/'):return '03/K-PLASTIC-003/production/'+p.name
 raise RuntimeError(str(p))
def cp(p,q):q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q)
srcs=[*sorted((shelf/'production/meshes').glob('*.obj')),shelf/'production/O-ILIGHT-005.tscn',shelf/'production/ScopeShelfWash.gd',shelf/'production/inspection/real_service_recess.tscn',shelf/'production/inspection/real_service_recess.gd']
shelf_pins={}
def walk(x):
 if isinstance(x,dict):
  if 'sha256' in x:
   for k in ['path','rel','local_path','local_source']:
    if k in x:shelf_pins[x[k]]=x['sha256']
  for v in x.values():walk(v)
 elif isinstance(x,list):
  for v in x:walk(v)
walk(fi)
held={}
for p in srcs:
 rel=p.relative_to(shelf).as_posix();assert sh(p)==shelf_pins[rel],(rel,list(shelf_pins)[:3]);held[rel]=sh(p)
for d in donors:assert sh(maps/d['donor'])==d['sha256']
(ev/'held-originals.json').write_text(json.dumps({'frozen_shelf_handoff_sha256':sh(frozen),'actual_shelf_files':held,'additional_unchanged_donors':donors},indent=2)+'\n')
for lab,prefix in [('primary','work/map001/assets'),('relocated','variant/private/kit')]:
 with tempfile.TemporaryDirectory(dir=r/'fixture')as t:
  b=Path(t); kit=b/prefix;loc=kit/'06/O-FLICKER-002'
  for p in [*sorted((r/'production').glob('*')),*sorted((r/'inspection').glob('*'))]:
   if p.suffix in {'.gd','.tres','.tscn'}:cp(p,loc/p.relative_to(r))
  for p in srcs:cp(p,kit/'06/O-ILIGHT-005'/p.relative_to(shelf))
  for d in donors:
   p=Path(d['donor']);rel=peerrel(p);cp(maps/p,(kit if rel.startswith(('01/','03/')) else b)/rel)
  main='res://'+prefix+'/06/O-FLICKER-002'
  (b/'project.godot').write_text('config_version=5\n[application]\nrun/main_scene="'+main+'/inspection/real_service_return.tscn"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n[threading]\nworker_pool/max_threads=2\n')
  env=os.environ|{'SAG_PATH':main,'SAG_EVIDENCE':str(ev/(lab+'-native.json')),'SAG_LIVE':str(ev/(lab+'-engine-loop.json'))}
  for k in ['CONFIG','RUNTIME','DATA','CACHE']:
   p=b/'.tmp-xdg'/k;p.mkdir(parents=True);env['XDG_'+k+('_DIR'if k=='RUNTIME'else '_HOME')]=str(p)
  for name,args in [('import',['--editor','--import']),('run',['--script',main+'/inspection/verify.gd']),('engine-loop',['--fixed-fps','60','--script',main+'/inspection/verify_engine_loop.gd'])]:
   out=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(b),*args],env=env,capture_output=True,text=True,timeout=105);log=out.stdout+'\n'+out.stderr;(ev/(lab+'-'+name+'.log')).write_text(log)
   if out.returncode or 'ERROR:' in log or 'SCRIPT ERROR' in log:print(log[-4500:]);raise SystemExit(1)
  d=json.loads((ev/(lab+'-native.json')).read_text());assert not d['failed'];print(lab,d['checks'],d['source_min_time_s'],d['optic_min_time_s'],flush=True)
