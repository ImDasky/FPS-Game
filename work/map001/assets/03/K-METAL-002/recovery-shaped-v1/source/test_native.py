"""Copy frozen native bodies into a detached Godot root. No game path mutation."""
import pathlib,json,hashlib,shutil,subprocess,sys,os
root=pathlib.Path(__file__).resolve().parents[1];base=pathlib.Path(sys.argv[1]).resolve();out=pathlib.Path(sys.argv[2]).resolve()
out.mkdir(exist_ok=False,parents=True);(out/'textures').mkdir()
for f in (root/'production').iterdir():
 if f.is_file():shutil.copyfile(f,out/f.name)
for f in (base/'textures').glob('TEX_URB_Corrugated_Iron_001_*.png'):
 basepin=next(v['runtime_sha256'] for v in json.loads((root/'source/reference/registered-coupon.json').read_text())['roles'] if f.name.endswith('_'+v['role']+'.png'));assert hashlib.sha256(f.read_bytes()).hexdigest()==basepin;shutil.copyfile(f,out/'textures'/f.name)
for f in (root/'production/textures').glob('*.png'):shutil.copyfile(f,out/'textures'/f.name)
for f in [(base/'MAT_URB_Corrugated_Iron_001.tres','MAT_URB_Corrugated_Iron_001.tres'),(root/'source/reference/original-shaped.tres','MAT_URB_Corrugated_Iron_Shaped_001.tres'),(root/'evidence/authored-shape-and-normal.json','authored-shape-and-normal.json'),(root/'source/native_verify.gd','native_verify.gd')]:shutil.copyfile(f[0],out/f[1])
(out/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Map001 five-rib recovery witness"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
env=dict(os.environ,GODOT_SILENCE_ROOT_WARNING='1',XDG_CACHE_HOME=str(out/'cache'),XDG_CONFIG_HOME=str(out/'config'),XDG_DATA_HOME=str(out/'data'))
for tag,args in [('import',['--editor','--import']),('native',['--script','res://native_verify.gd'])]:
 q=subprocess.run(['godot','--headless','--path',str(out),*args],capture_output=True,text=True,env=env,timeout=160);(out/(tag+'.log')).write_text(q.stdout+q.stderr);print(tag,q.returncode,(q.stdout+q.stderr)[-400:],flush=True);assert q.returncode==0 and 'SCRIPT ERROR' not in q.stderr and 'ERROR:' not in q.stderr
proof=out/'native-panels/native-proof.json';assert not json.loads(proof.read_text())['errors'];shutil.copyfile(proof,root/'evidence'/('verified-'+out.name+'.json'))
