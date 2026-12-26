"""Calder native prefab, independently rebuilt at two host depths. No Blender, X11
or GPU is required for data verification; none is inferred. Hash-pinned original
shared material resources copied from the project's own checkout."""
from pathlib import Path
import tempfile,argparse,subprocess,os,json,shutil,hashlib
p=argparse.ArgumentParser();p.add_argument('--repo',required=True,type=Path);p.add_argument('--visual-export',type=Path);a=p.parse_args();repo=a.repo.resolve()
r=Path(__file__).resolve().parents[1];pins=json.loads((r/'evidence/shared-material-pins.json').read_text());base='work/map001/assets/'
if a.visual_export:a.visual_export.mkdir(exist_ok=True,parents=True)
for x in pins:assert hashlib.sha256((repo/x['repo']).read_bytes()).hexdigest()==x['sha256']
for lab,prefix in [('primary','work/map001/assets'),('relocated','independent/receiver/nested/modular/art')]:
 with tempfile.TemporaryDirectory() as t:
  h=Path(t);src=h/prefix/'06/O-ILIGHT-006';src.mkdir(parents=True)
  for x in pins:
   rel=x['repo'].split(base)[1];dst=h/prefix/rel;dst.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(repo/x['repo'],dst)
  shutil.copytree(r/'production',src/'production');shutil.copytree(r/'inspection',src/'inspection')
  (h/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Calder aperture coupon"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n[threading]\nworker_pool/max_threads=2\n')
  env=os.environ|{'CALDER_HOME':'res://'+prefix+'/06/O-ILIGHT-006','CALDER_JSON':str(h/'native-receipt.json'),'CALDER_SOURCE':str(a.visual_export.resolve())if lab=='primary'and a.visual_export else ''}
  for k in ('CACHE','CONFIG','DATA','RUNTIME'):
   x=h/('.run-'+k.lower());x.mkdir();env['XDG_'+k+('_DIR' if k=='RUNTIME' else '_HOME')]=str(x)
  for flags in [['--editor','--import'],['--fixed-fps','60','--script',env['CALDER_HOME']+'/inspection/validate.gd']]:
   # The flag list is deliberately literal: no game autoload or script is edited.
   run=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(h),*flags],text=True,capture_output=True,timeout=120,env=env)
   ll=run.stdout+'\n'+run.stderr
   if run.returncode or 'ERROR:' in ll:
    more=(h/'native-receipt.json').read_text() if (h/'native-receipt.json').exists() else ''
    raise RuntimeError(ll[-3500:]+'\n'+more[-1100:])
  j=json.loads((h/'native-receipt.json').read_text());assert j['failures']==[];shutil.copyfile(h/'native-receipt.json',r/'evidence'/(lab+'-native.json'));print(lab,j['checks'],j['totals_near_far'],j['optical_first_hit_surfaces'],j['worst_seat_gap_mm'],flush=True)
assert (r/'evidence/primary-native.json').read_bytes()==(r/'evidence/relocated-native.json').read_bytes()
