"""Compare R1 and R2 from a cold, relocated scene import, including all original
emission, material, interaction and functional checks from the retained baseline.
The additional 605-step morph/atlas test is separate. Never writes R1."""
from pathlib import Path
import argparse,hashlib,json,os,shutil,subprocess,tempfile
p=argparse.ArgumentParser();p.add_argument('--grate-source',required=True,type=Path);p.add_argument('--study',type=Path);a=p.parse_args()
r=Path(__file__).resolve().parents[1];old=r.parent;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
if a.study:a.study.mkdir(exist_ok=True,parents=True)
for s in json.loads((old/'evidence/native-core-freeze.json').read_text())['files']:
 assert sha(old/s['rel'])==s['sha256'],s['rel']
for s in json.loads((old/'evidence/fixture-pins.json').read_text()):assert sha(a.grate_source/s['file'])==s['sha256']
for lab,base in [('primary','work/map001/detached'),('relocated','elsewhere/independent/urban/recipient')]:
 with tempfile.TemporaryDirectory() as tmp:
  h=Path(tmp);shutil.copytree(old/'production',h/base/'VFX/production');shutil.copytree(r/'production',h/base/'VFX/r2/production');shutil.copytree(a.grate_source,h/base/'Grate')
  t=(old/'inspection/verify.gd').read_text()
  for x,z in [('/VFX/PF_URB_Fell_FrostAir_002.tscn','/VFX/r2/production/PF_URB_Fell_FrostAir_002_R2.tscn'),('/VFX/TEX_URB_FellCondensation_Opacity.png','/VFX/r2/production/TEX_URB_FellRolledUpper_002.png')]:
   assert t.count(x)==1;t=t.replace(x,z)
  (h/'original32.gd').write_text(t);shutil.copyfile(r/'inspection/compare_morph.gd',h/'morph.gd')
  (h/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Fell upper folds paired check"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n[threading]\nworker_pool/max_threads=2\n')
  result=h/'receipts';result.mkdir();env=os.environ|{'FELL_HOME':'res://'+base,'FELL_RECEIPTS':str(result),'FELL_VISUAL_EXPORT':'','FELL_MORPH_EXPORT':str(a.study.resolve()) if a.study and lab=='primary' else ''}
  for z in ['CACHE','CONFIG','DATA','RUNTIME']:
   q=h/('xdg-'+z.lower());q.mkdir();env['XDG_'+z+('_DIR'if z=='RUNTIME'else'_HOME')]=str(q)
  for cmd in [['--editor','--import'],['--fixed-fps','60','--quit-after','1500','--script','res://original32.gd'],['--fixed-fps','60','--quit-after','1500','--script','res://morph.gd']]:
   pro=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(h),*cmd],capture_output=True,text=True,env=env,timeout=90)
   log=pro.stdout+'\n'+pro.stderr
   if pro.returncode or 'ERROR:' in log:
    print(log[-5000:],flush=True)
    for z in result.iterdir():print(z.name,z.read_text()[-2300:],flush=True)
    raise SystemExit(pro.returncode or 3)
  for orig,tag in [('native','original32'),('morph','morph')]:
   src=result/(orig+'.json');j=json.loads(src.read_text());assert not j['failures'];shutil.copyfile(src,r/'evidence'/(lab+'-'+tag+'.json'));print(lab,tag,j['checks'],j.get('native_geometry_shape_arrays_exposed'),flush=True)
for tag in ['original32','morph']:assert (r/'evidence'/('primary-'+tag+'.json')).read_bytes()==(r/'evidence'/('relocated-'+tag+'.json')).read_bytes()
