from pathlib import Path
import tempfile,os,sys,subprocess,shutil
r=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as t:
 h=Path(t);(h/'project.godot').write_text('config_version=5\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 shutil.copyfile(r/'source/bake_lens.gd',h/'bake.gd')
 env=os.environ.copy();env.update({'LENS_SRC':str(r/'source/lip-lens.json'),'LENS_RES':'res://sill.res'})
 for k in ['CACHE','DATA','CONFIG','RUNTIME']:
  f=h/('private-'+k);f.mkdir(0o700)
  env['XDG_'+k+('_DIR' if k=='RUNTIME' else '_HOME')]=str(f)
 p=subprocess.run(['godot','--headless','--path',str(h),'--script','res://bake.gd'],env=env,capture_output=True,text=True,timeout=30);print(p.stdout,p.stderr)
 if p.returncode or 'ERROR:'in p.stderr:sys.exit(1)
 shutil.copyfile(h/'sill.res',r/'production/SM_URB_RillwellLipLens_002.res')
