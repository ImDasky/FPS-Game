"""Stage only actual standalone meshes into exact existing original receiver fixture. Explicitly do NOT stage/load production scene or missing material resources. No substitute material. Scope: native physical mesh and actual receiver geometry only."""
from pathlib import Path
import os,json,hashlib,shutil,subprocess,time
P=Path(__file__).resolve().parents[1];assets=P.parents[2]/'assets';root=Path(os.environ['FOLDED_BOARD_NATIVE_HOST']);home=root/'home';cfg=json.load(open(P/'proof/authored-folded-board-source.json'));pins=json.load(open(P/'author/original-stock-pins.json'));sha=lambda b:hashlib.sha256(b).hexdigest();paths=[]
def guard():
 for r in pins['receiver_pins']:
  t=r['fixture'];dst=t.replace('threshold/','host/',1)if t.startswith('threshold/')else t.removeprefix('donors/');b=(root/dst).read_bytes();assert len(b)==r['bytes']and sha(b)==r['sha256']
guard()
for a in cfg['assets']:
 for _,r in a['actual_meshed_source'].items():
  p=assets/'04'/a['asset_id']/'r1-folded-source-draft/production/meshes'/Path(r['path']).name;b=p.read_bytes();assert sha(b)==r['sha256'];q=root/r['path'];q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b);paths.append((p,q))
  if p.with_suffix('.obj.import').exists():q.with_suffix('.obj.import').write_bytes(p.with_suffix('.obj.import').read_bytes())
shutil.copyfile(P/'proof/authored-folded-board-source.json',root/'folded-board-geometry-cfg.json');shutil.copyfile(P/'author/verify_mesh_only.gd',root/'folded-board-verify-mesh-only.gd');out=root/'folded-board-native-result.json'
env=dict(os.environ,HOME=str(home),XDG_CONFIG_HOME=str(home/'config'),XDG_DATA_HOME=str(home/'data'),XDG_CACHE_HOME=str(home/'cache'),GODOT_SILENCE_ROOT_WARNING='1',FOLDED_BOARD_NATIVE_RESULT=str(out))
def imp():
 t=time.monotonic();r=subprocess.run(['godot','--headless','--path',str(root),'--editor','--import','--quit'],env=env,capture_output=True,text=True,timeout=180);assert r.returncode==0 and 'ERROR:'not in r.stderr,(r.returncode,r.stderr[-4000:]);return time.monotonic()-t
dt=imp();changed=False
for p,q in paths:
 i=q.with_suffix('.obj.import');s=i.read_text();assert 'force_disable_mesh_compression='in s
 if 'force_disable_mesh_compression=false'in s:changed=True;s=s.replace('force_disable_mesh_compression=false','force_disable_mesh_compression=true');i.write_text(s)
 p.with_suffix('.obj.import').write_text(s)
dt2=imp()if changed else 0.
for p,q in paths:assert sha(p.read_bytes())==sha(q.read_bytes())and 'force_disable_mesh_compression=true'in q.with_suffix('.obj.import').read_text()
t=time.monotonic();r=subprocess.run(['godot','--headless','--path',str(root),'--script','res://folded-board-verify-mesh-only.gd'],env=env,capture_output=True,text=True,timeout=120);elapsed=time.monotonic()-t;print('actual source geometry import',dt,'uncompressed reimport',dt2,'direct standalone validation',elapsed,'exit',r.returncode,r.stdout[-4000:],r.stderr[-3000:],flush=True);assert out.exists();guard();d=json.loads(out.read_text());d['actual_source_only_first_import_seconds']=dt;d['actual_import_precision_reimport_seconds']=dt2;d['actual_native_mesh_only_validation_seconds']=elapsed;d['actual_native_exit']=r.returncode;d['native_stderr']=r.stderr;d['actual_exact_existing_receiver_source_paths']=len(pins['receiver_pins']);d['production_scene_loaded']=False;d['runtime_materials_loaded']=False;(P/'proof/actual-native-standalone-folded-board.json').write_text(json.dumps(d,indent=2)+'\n');print(d['native_scope_total'],d['native_scope_failures'],flush=True)
