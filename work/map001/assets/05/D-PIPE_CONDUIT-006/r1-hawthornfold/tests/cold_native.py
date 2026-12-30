from pathlib import Path
import sys,subprocess,os,json,hashlib,shutil
r,h,w,out=map(lambda p:Path(p).resolve(),sys.argv[1:5]);reg=json.loads((r/'source/receiver-pins.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def link(f,p,expected=None):
 if expected:assert sha(f)==expected,(f,expected)
 p.parent.mkdir(exist_ok=True,parents=True);assert not p.exists();os.link(f,p)
for i,n in enumerate(['one','different/second/host']):
 H=out/n;H.mkdir(parents=True,exist_ok=True);(H/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Map001 actual Hawthornfold fit"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 for q in reg['visual_receiver']['mesh_bodies']:
  f=Path('assets/map001/architecture/A-WALL-008')/q['filename'];link(h/f,H/f,q['sha256'])
 for q in reg['visual_receiver']['material_bodies']:
  f=Path(q['filename'])if q['filename'].endswith('.tres')else Path('textures')/q['filename'];link(h/f,H/f,q['sha256'])
 f=Path('PF_ExactWicklowCollisionReceiver.tscn');link(w/f,H/f,reg['native_receiver']['existing_native_diagnostic_receiver_body']['sha256'])
 for f in (r/'production').rglob('*'):
  if f.is_file():link(f,H/'hawthornfold'/f.relative_to(r/'production'))
 link(r/'tests/verify_native.gd',H/'test.gd')
 for name,args in [('import',['--import']),('verify',['--script','res://test.gd'])]:
  p=H/(name+'.log')
  with p.open('wb')as f:ret=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(H),*args],stdout=f,stderr=subprocess.STDOUT,timeout=160)
  log=p.read_text();shutil.copyfile(p,r/f'evidence/host-{i+1}-{name}.log');print(name,ret.returncode,log[-450:],flush=True);assert ret.returncode==0 and 'ERROR:'not in log
 j=json.loads((H/'hawthornfold-native.json').read_text());assert j['status']=='PASS';shutil.copyfile(H/'hawthornfold-native.json',r/f'evidence/host-{i+1}.json');print(j,flush=True)
