"""Load exact R2/R21 actual exported native mesh bodies in one cold resource host; actual Godot decoded native attribute/index byte count, no GPU claim."""
from pathlib import Path
import tempfile,shutil,subprocess,sys,os,json,hashlib
r=Path(__file__).resolve().parents[1];R2=Path(sys.argv[-1]);a=R2/'production/SM_Tallowick_BuffBrick_1_1_Near_LipR2.obj';b=r/'production/SM_Tallowick_BuffBrick_1_1_Near_LipR21.obj';d=json.loads((r/'evidence/actual-localized-optimized-lip-topology.json').read_text());assert hashlib.sha256(a.read_bytes()).hexdigest()==d['exact_r2_prior_near_sha256'] and hashlib.sha256(b.read_bytes()).hexdigest()==d['new_actual_near_sha256']
with tempfile.TemporaryDirectory()as td:
 p=Path(td);(p/'project.godot').write_text('[application]\nconfig/name="Native actual stored array comparison"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n');shutil.copyfile(r/'source/verify_r2_r21_native_array_counts.gd',p/'verify.gd')
 for name,f in [('prior',a),('optimized',b)]:
  x=p/name;x.mkdir();shutil.copyfile(f,x/f.name);shutil.copyfile(f.with_suffix('.obj.import'),x/(f.name+'.import'))
 env={**os.environ,**{k:str(p/'roots'/k)for k in ['XDG_CONFIG_HOME','XDG_DATA_HOME','XDG_CACHE_HOME']}}
 def go(cmd):return subprocess.run(['godot','--headless','--path',str(p),*cmd],env=env,text=True,capture_output=True,timeout=100)
 x=go(['--editor','--import','--quit']);assert x.returncode==0,x.stdout+x.stderr
 x=go(['-s','res://verify.gd']);print(x.stdout,x.stderr);assert x.returncode==0,x.stdout+x.stderr
 shutil.copyfile(p/'actual-native-array-counts.json',r/'evidence/actual-r2-r21-native-array-counts.json')
