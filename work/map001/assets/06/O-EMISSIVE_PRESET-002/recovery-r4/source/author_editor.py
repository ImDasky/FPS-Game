"""Serialize the unmodified native source geometry once; never overwrites saved body files."""
from pathlib import Path
import os,tempfile,shutil,subprocess,json
r=Path(__file__).resolve().parents[1];out=r/'production/editor';canon='work/map001/assets/06/O-EMISSIVE_PRESET-002/recovery-r4/production'
expect=['BrushedCarrier','OpalBackprint','ProtectiveCover'];assert not any((out/(s+'.tres')).exists() for s in expect),'Refusing to overwrite existing geometry'
with tempfile.TemporaryDirectory() as tmp:
 d=Path(tmp);shutil.copytree(r/'production',d/canon,ignore=shutil.ignore_patterns('editor'));shutil.copyfile(r/'source/export_native_meshes.gd',d/'export.gd');(d/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Varris native serialisation"\n[threading]\nworker_pool/max_threads=2\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n');env=os.environ.copy();q=d/'launch';q.mkdir(mode=0o700)
 for k in ('CACHE','CONFIG','DATA','RUNTIME'):env['XDG_'+k+('_DIR' if k=='RUNTIME' else '_HOME')]=str(q)
 env|={'VARRIS_HOME':'res://'+canon,'VARRIS_NATIVE_OUT':str(out)}
 for args in [['--editor','--import'],['--fixed-fps','60','--script','res://export.gd']]:
  z=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(d),*args],env=env,capture_output=True,text=True,timeout=35);assert z.returncode==0 and 'ERROR:' not in z.stdout+z.stderr,z.stdout+z.stderr
 for s in expect:
  f=out/(s+'.tres');assert f.stat().st_size>1000 and 'ArrayMesh' in f.read_text()[:100];print(f.name,f.stat().st_size)
