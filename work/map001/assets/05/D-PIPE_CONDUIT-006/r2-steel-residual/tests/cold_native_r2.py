"""Two fresh hosts, exact prior native bodies and native wrapper, same existing receiver, then the R2 material-only override. No original bodies bundled."""
from pathlib import Path
import sys,json,hashlib,subprocess,os,shutil
r,o,w,receiver,out=map(lambda p:Path(p).resolve(),sys.argv[1:6]);reg=json.loads((o/'source/receiver-pins.json').read_text());oreg=json.loads((o/'production/Hawthornfold-physical-register.json').read_text());rr=json.loads((r/'evidence/source-scan-derivation.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def l(f,d,expected=None):
 if expected:assert sha(f)==expected,(f,expected)
 d.parent.mkdir(exist_ok=True,parents=True);assert not d.exists();os.link(f,d)
for i,path in enumerate(['one','isolated/second/root']):
 h=out/path;h.mkdir(exist_ok=True,parents=True);(h/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Actual Hawthornfold material revision"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 for q in reg['visual_receiver']['mesh_bodies']:
  f=Path('assets/map001/architecture/A-WALL-008')/q['filename'];l(w/f,h/f,q['sha256'])
 for q in reg['visual_receiver']['material_bodies']:
  f=Path(q['filename']) if q['filename'].endswith('.tres')else Path('textures')/q['filename'];l(w/f,h/f,q['sha256'])
 f=Path('PF_ExactWicklowCollisionReceiver.tscn');l(receiver/f,h/f,reg['native_receiver']['existing_native_diagnostic_receiver_body']['sha256'])
 for f in sorted((o/'production').rglob('*')):
  if not f.is_file():continue
  p=f.relative_to(o/'production');pin=oreg['actual_tiers']['Near'if 'Near' in f.name else'Far']['sha256'] if f.suffix=='.glb'else None;l(f,h/'hawthornfold'/p,pin)
 for f in sorted((r/'production').rglob('*')):
  if not f.is_file():continue
  p=f.relative_to(r/'production');pin=rr['actual_unique_output'].get(f.name,{}).get('sha256');l(f,h/'hawthornfold_r2'/p,pin)
 l(r/'tests/verify_r2_native.gd',h/'test.gd')
 for stage,args in [('import',['--import']),('verify',['--script','res://test.gd'])]:
  p=h/(stage+'.log')
  with p.open('wb')as fd:proc=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(h),*args],stdout=fd,stderr=subprocess.STDOUT,timeout=160)
  t=p.read_text();shutil.copyfile(p,r/f'evidence/host-{i+1}-{stage}.log');print(stage,proc.returncode,t[-500:],flush=True);assert proc.returncode==0 and 'ERROR:'not in t
 j=json.loads((h/'hawthornfold-r2-native.json').read_text());assert j['status']=='PASS';shutil.copyfile(h/'hawthornfold-r2-native.json',r/f'evidence/host-{i+1}.json');print(j,flush=True)
