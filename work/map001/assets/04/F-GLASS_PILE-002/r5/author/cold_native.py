"""Two new independent Godot 4.8 compatibility/headless projects. Native import, transforms, resource identity and all 3×576 imported data bytes per material. Run previous true D-SIDEWALK-003 collision/seat validation against the *inherited R5* scene. There is no GUI or graphics claim."""
from pathlib import Path
import os,sys,tempfile,shutil,subprocess,json
R5=Path(__file__).resolve().parents[1];R4=Path(os.environ.get('COMBER_R4',R5.parent/'r4')).resolve()
host=Path(os.environ['COMBER_HOST']).resolve();R5Canonical='work/map001/assets/04/F-GLASS_PILE-002/'
def exe(d,env,*args):
 p=subprocess.run(['godot','--headless','--path',str(d),*args],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,timeout=180);bad=[l for l in(p.stdout+p.stderr).splitlines()if 'ERROR:'in l or 'SCRIPT ERROR:'in l]
 if p.returncode or bad:print(p.returncode,(p.stdout+'\n'+p.stderr)[-3900:]);raise SystemExit(5)
 return p.stdout
for label,loc in [('canonical',R5Canonical),('relocated','isolated/nested/F-GLASS_PILE-002/')]:
 with tempfile.TemporaryDirectory(prefix='comber-r5-headless-')as dd:
  d=Path(dd);home=d/'home';home.mkdir();env=dict(os.environ,HOME=str(home),XDG_DATA_HOME=str(home/'data'),XDG_CONFIG_HOME=str(home/'config'),XDG_CACHE_HOME=str(home/'cache'),GODOT_SILENCE_ROOT_WARNING='1',COMBER_FIXTURE_PATH='res://'+loc.rstrip('/'))
  (d/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Comber R5 source reopening"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
  lat=d/loc
  for rev,src in [('r4',R4),('r5',R5)]:shutil.copytree(src/'production',lat/rev/'production',ignore=shutil.ignore_patterns('*.b64part'))
  shutil.copytree(host/'threshold',d/'host',ignore=shutil.ignore_patterns('*.b64part'));shutil.copytree(host/'donors',d,dirs_exist_ok=True,ignore=shutil.ignore_patterns('*.b64part'))
  for q in ['sections.json','form-metrics.json']:shutil.copyfile(R4/'proof'/q,d/q)
  shutil.copyfile(R5/'author/cold_native.gd',d/'verify.gd')
  orig=(R4/'author/verify.gd').read_text().replace('"res://library/F-GLASS_PILE-002.tscn"',f'"res://{loc}r5/production/F-GLASS_PILE-002.tscn"').replace('res://library/maps/',f'res://{loc}r4/production/maps/');(d/'baseline.gd').write_text(orig)
  exe(d,env,'--editor','--import','--quit')
  # Capture generated import settings exactly from the canonical host, replacing random UID per project with .import settings actually used in the first canonical project.
  if label=='canonical':
   for f in (lat/'r5/production/maps').glob('*.png.import'): 
    target=R5/'production/maps'/f.name
    if not target.exists():shutil.copyfile(f,target)
  for script,start,name in [('verify.gd','COMBER_R5 ','native'),('baseline.gd','COMBER_RESULT ','original93')]:
   s=exe(d,env,'--script','res://'+script);line=next(l for l in s.splitlines()if l.startswith(start));rec=json.loads(line[len(start):]);(R5/'proof'/f'{label}-{name}.json').write_text(json.dumps(rec,indent=2)+'\n');print(label,name,rec['count'],rec['failed'],flush=True)
