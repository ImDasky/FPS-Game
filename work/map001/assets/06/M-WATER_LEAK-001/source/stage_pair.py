"""Cold joint witness of the untouched historical Godot A-ROOF-002 and genuine
new effect. Dedicated generated wet receiver with retained Asphalt033 source."""
from pathlib import Path
import hashlib,json,tempfile,os,sys,subprocess,shutil,argparse
p=argparse.ArgumentParser();p.add_argument('--roof',type=Path,required=True);p.add_argument('--concrete-host',type=Path,required=True);p.add_argument('--asphalt-host',type=Path,required=True);p.add_argument('--study',type=Path);a=p.parse_args()
r=Path(__file__).resolve().parents[1];h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();rp=a.roof/'source-recovery-pins.json';assert h(rp)=='066a53cc8e9d9a0d2c917ffb6ba97f73a0874c1ccb51c63551c29f5f1c9f72e1'
tracks=json.loads((a.roof/'source/shared-material.lock.json').read_text())['files'];hp=json.loads((r/'evidence/fixture-external-hashes.json').read_text());addrs=[]
for s,sha in tracks.items():d=Path(s.removeprefix('production/'));src=a.concrete_host/d;assert h(src)==sha,(d,h(src),sha);addrs.append((src,d))
for d,sha in hp['asphalt'].items():
 src=a.asphalt_host/d;assert h(src)==sha;(addrs.append((src,Path(d))))
for d,sha in hp['roof_native'].items():
 src=a.roof/'source/native'/d;assert h(src)==sha;addrs.append((src,Path('receivers/cop')/d))
if a.study:a.study.mkdir(exist_ok=True,parents=True)
for tag,prefix in [('primary','work/map001/assets/06/M-WATER_LEAK-001'),('relocated','optional/showcase/isolated/art')]:
 with tempfile.TemporaryDirectory() as t:
  ht=Path(t)
  for src,d in addrs:
   target=ht/d;target.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(src,target)
  for d in ['production','inspection']:shutil.copytree(r/d,ht/prefix/d)
  (ht/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Neris on retained coping"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n[threading]\nworker_pool/max_threads=2\n')
  env=os.environ|{'NERIS_HOME':'res://'+prefix,'NERIS_RECEIPT':str(ht/'receiver.json'),'NERIS_EXPORT':str(a.study.resolve())if a.study and tag=='primary'else''}
  for k in ['CACHE','DATA','CONFIG','RUNTIME']:
   ss=ht/('xdg-'+k.lower());ss.mkdir();env['XDG_'+k+('_DIR'if k=='RUNTIME'else'_HOME')]=str(ss)
  for flags in [['--editor','--import'],['--quit-after','480','--fixed-fps','60','--script','res://'+prefix+'/inspection/check_receivers.gd']]:
   x=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(ht),*flags],env=env,capture_output=True,text=True,timeout=100)
   if x.returncode or 'ERROR:' in x.stdout+x.stderr:
    print((x.stdout+x.stderr)[-4500:],flush=True);print((ht/'receiver.json').read_text()if(ht/'receiver.json').exists()else'no receipt',flush=True);raise SystemExit(x.returncode or 1)
  j=json.loads((ht/'receiver.json').read_text());assert not j['failures'];shutil.copyfile(ht/'receiver.json',r/'evidence'/(tag+'-attached-case.json'));print(tag,j['checks'],j['original_roof_readbacks'],j['minimum_water_depth_under_largest_crest_m'],flush=True)
assert (r/'evidence/primary-attached-case.json').read_bytes()==(r/'evidence/relocated-attached-case.json').read_bytes()
