"""Build real engine LOD streams for the exact preserved R2 near mesh. Pass its .res file."""
from pathlib import Path
import shutil,tempfile,os,subprocess,sys,json
r=Path(__file__).resolve().parents[1];h0=Path(sys.argv[1]).resolve();source=h0.parents[1]/'source/lip-lens.json';assert source.is_file()
with tempfile.TemporaryDirectory() as t:
 h=Path(t);shutil.copyfile(h0,h/'near-original.res');shutil.copyfile(r/'source/bake_optical_lods.gd',h/'run.gd');(h/'project.godot').write_text('config_version=5\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 env=os.environ.copy();env.update({'LENS_NORMAL_SOURCE':str(source),'LENS_LODS':str(r/'source/registered-lens-lod-indices.json'),'LENS_BOUNDS':str(r/'evidence/registered-low-detail-geometry.json')})
 for k in ('CACHE','CONFIG','DATA','RUNTIME'):
  x=h/('private-'+k);x.mkdir(0o700);env['XDG_'+k+('_DIR' if k=='RUNTIME' else '_HOME')]=str(x)
 b=subprocess.run(['godot','--headless','--path',str(h),'--script','res://run.gd','--quit-after','20'],env=env,capture_output=True,text=True,timeout=45);text=b.stdout+b.stderr
 if b.returncode or 'ERROR:'in text:raise RuntimeError(text)
 line=next(l for l in text.splitlines() if l.startswith('{'));d=json.loads(line);print(d);(r/'evidence/reopened-native-lods.json').write_text(json.dumps(d,indent=2)+'\n');shutil.copyfile(h/'optical-lods.res',r/'production/SM_URB_RillwellOpticalLODs_002.res')
