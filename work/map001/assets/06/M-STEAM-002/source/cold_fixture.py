"""Fresh detached actual Godot hosts. Input is the original eight-file D-GRATE-002
R2 source from the checked-out FPS game, not an artistic substitute."""
from pathlib import Path
import argparse,hashlib,tempfile,shutil,subprocess,os,json
p=argparse.ArgumentParser();p.add_argument('--grate-source',type=Path,required=True);p.add_argument('--visual-export',type=Path,default=None);a=p.parse_args()
r=Path(__file__).resolve().parents[1];s=a.grate_source;e=r/'evidence';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pin=json.loads((e/'fixture-pins.json').read_text())
for x in pin:assert sha(s/x['file'])==x['sha256']
if a.visual_export:a.visual_export.mkdir(parents=True,exist_ok=True)
for tag,base in [('primary','work/map001/detached'),('relocated','another/urban/receiver')]:
 with tempfile.TemporaryDirectory() as tmp:
  h=Path(tmp)
  (h/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Fell frost air fixture"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n[threading]\nworker_pool/max_threads=2\n')
  shutil.copytree(s,h/base/'Grate');shutil.copytree(r/'production',h/base/'VFX');shutil.copyfile(r/'inspection/verify.gd',h/'verify.gd')
  result=h/'receipts';result.mkdir();env=os.environ|{'FELL_HOME':'res://'+base,'FELL_RECEIPTS':str(result),'FELL_VISUAL_EXPORT':str(a.visual_export.resolve()) if a.visual_export and tag=='primary' else ''}
  for k in ('CACHE','DATA','CONFIG','RUNTIME'):
   q=h/('xdg-'+k.lower());q.mkdir();env['XDG_'+k+('_DIR' if k=='RUNTIME' else '_HOME')]=str(q)
  for flags in [['--editor','--import'],['--fixed-fps','60','--script','res://verify.gd']]:
   run=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(h),*flags],capture_output=True,text=True,timeout=90,env=env)
   log=run.stdout+'\n'+run.stderr
   if 'ERROR:' in log or run.returncode:
    detail=(result/'native.json').read_text() if (result/'native.json').exists() else ''
    raise RuntimeError(log[-2800:]+'\n'+detail[-1500:])
  data=json.loads((result/'native.json').read_text());assert not data['failures'];shutil.copyfile(result/'native.json',e/(tag+'-native.json'))
  print(tag,data['checks'],data['max_alpha'],data['physical_aperture_hits_clear_per_LOD'],data['observed_footprint_AABB'],flush=True)
assert (e/'primary-native.json').read_bytes()==(e/'relocated-native.json').read_bytes()
