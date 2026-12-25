"""Two separate cold Godot 4.8 native resource hosts and nested resource roots. These are NOT rendered GPU tests."""
from pathlib import Path
import shutil,json,os,tempfile,subprocess,hashlib
r=Path(__file__).resolve().parents[1];source=r/'production';(r/'fixture').mkdir(exist_ok=True)
files=[p for p in source.rglob('*') if p.is_file() and '.godot' not in p.parts and p.name!='project.godot' and not p.name.endswith('.uid') and (not p.name.endswith('.import') or p.name.endswith('.png.import'))]
for h,path in [('primary',''),('relocated','urban/v3/detail/etched-privacy-panel')]:
 with tempfile.TemporaryDirectory(prefix=h+'-cold-',dir=r/'fixture') as tmp:
  host=Path(tmp);dest=host/path;dest.mkdir(parents=True,exist_ok=True);e=r/'evidence';shutil.copyfile(source/'project.godot',host/'project.godot')
  native='res://'+path+'/' if path else 'res://'
  cfg=(host/'project.godot').read_text().replace('res://inspection/inspection.tscn',native+'inspection/inspection.tscn');(host/'project.godot').write_text(cfg)
  for p in files:
   q=dest/p.relative_to(source);q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q)
  env=os.environ.copy()|{'ETCH_ROOT':native if path else '','ETCH_EVIDENCE':str(e/(h+'_native.json'))}
  for k in ['CACHE','DATA','CONFIG','RUNTIME']:
   d=host/('.local/'+k.lower());d.mkdir(parents=True);env['XDG_'+k+('_DIR' if k=='RUNTIME' else '_HOME')]=str(d)
  for cmd,tag in [(['--editor','--import'],'import'),(['--script',native+'inspection/verify.gd'],'native')]:
   proc=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(host),*cmd],env=env,capture_output=True,text=True,timeout=90)
   log=proc.stdout+'\n'+proc.stderr;(e/(h+'-'+tag+'.log')).write_text(log)
   if proc.returncode or 'SCRIPT ERROR' in log or 'ERROR:' in log:raise RuntimeError(log[-4300:])
  a=json.loads((e/(h+'_native.json')).read_text());assert a['result']=='PASS_NATIVE_MATERIAL_AND_GEOMETRY' and not a['failed'];print(h,a['checks'],a['actual_alternate_occluder_changed'],a['last_mip_rgb8'],flush=True)
