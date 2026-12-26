"""Native parse/structural and original movement comparison, no target graphics."""
import tempfile,json,sys,shutil,os,subprocess
from pathlib import Path
r=Path(__file__).resolve().parents[1]
for label,pref in [('primary','work/map001/assets/06/M-WATER_LEAK-001'),('relocated','detached/x/map/neris')]:
 with tempfile.TemporaryDirectory()as td:
  d=Path(td);base=d/pref;shutil.copytree(r.parent/'production',base/'production');shutil.copytree(r/'production',base/'r2/production');
  (d/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Isolated clear Neris"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n[threading]\nworker_pool/max_threads=2\n')
  env=os.environ|{'NERIS_HOME':'res://'+pref,'NERIS_RECEIPT':str(d/'inherit.json'),'NERIS_EXPORT':'','OPTICS_RECEIPT':str(d/'optics.json')}
  for k in ['CACHE','CONFIG','DATA','RUNTIME']:
   p=d/('local-'+k.lower());p.mkdir();env['XDG_'+k+('_DIR'if k=='RUNTIME'else'_HOME')]=str(p)
  for q in ['neris_gate_r2','check_optical_state']:shutil.copyfile(r/'inspection'/(q+'.gd'),d/(q+'.gd'))
  for a in [['--editor','--import'],['--fixed-fps','60','--quit-after','600','--script','res://neris_gate_r2.gd'],['--fixed-fps','60','--quit-after','600','--script','res://check_optical_state.gd']]:
   p=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(d),*a],capture_output=True,text=True,timeout=90,env=env)
   info=p.stdout+p.stderr
   if 'ERROR:'in info or p.returncode:
    print(info[-7000:]);print((d/'optics.json').read_text() if (d/'optics.json').exists() else '');raise SystemExit(p.returncode or 3)
  for q in ['inherit','optics']:
   k=json.loads((d/(q+'.json')).read_text());assert k['failures']==[];print(label,q,k['checks'],flush=True);shutil.copyfile(d/(q+'.json'),r/'evidence'/(label+'-'+q+'.json'))
for q in ['inherit','optics']:assert (r/'evidence'/('primary-'+q+'.json')).read_bytes()==(r/'evidence'/('relocated-'+q+'.json')).read_bytes()
